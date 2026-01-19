"""
JitsiBot Platform API - FastAPI Backend
Manages personas, rooms, bots, and conversations
"""
import os
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .database import get_db, init_db
from .models import Persona, Room, Bot, Conversation, MCPTool, PersonaMCPTool
from .schemas import (
    PersonaCreate, PersonaUpdate, PersonaResponse,
    RoomCreate, RoomUpdate, RoomResponse, RoomCreateResponse,
    BotCreate, BotResponse, BotStopResponse,
    ConversationCreate, ConversationResponse,
    MCPToolCreate, MCPToolResponse,
    DashboardMetrics
)
from .docker_manager import DockerManager

# Initialize FastAPI app
app = FastAPI(
    title="JitsiBot Platform API",
    description="API for managing AI bots in video conferences",
    version="1.0.0"
)

# CORS middleware (allow dashboard to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Docker manager
docker_manager = DockerManager()


# ==================== STARTUP/SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()
    print("JitsiBot API started successfully")


# ==================== ROOT ====================

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "JitsiBot Platform API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "personas": "/api/personas",
            "rooms": "/api/rooms",
            "bots": "/api/bots",
            "conversations": "/api/conversations",
            "metrics": "/api/metrics",
            "docs": "/docs"
        }
    }


# ==================== PERSONAS ====================

@app.post("/api/personas", response_model=PersonaResponse, status_code=201)
async def create_persona(persona: PersonaCreate, db: AsyncSession = Depends(get_db)):
    """Create a new persona"""
    # Check if name already exists
    result = await db.execute(select(Persona).where(Persona.name == persona.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"Persona with name '{persona.name}' already exists")

    new_persona = Persona(**persona.model_dump())
    db.add(new_persona)
    await db.commit()
    await db.refresh(new_persona)
    return new_persona


@app.get("/api/personas", response_model=List[PersonaResponse])
async def list_personas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """List all personas"""
    result = await db.execute(select(Persona).offset(skip).limit(limit))
    personas = result.scalars().all()
    return personas


@app.get("/api/personas/{persona_id}", response_model=PersonaResponse)
async def get_persona(persona_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific persona by ID"""
    persona = await db.get(Persona, persona_id)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    return persona


@app.put("/api/personas/{persona_id}", response_model=PersonaResponse)
async def update_persona(
    persona_id: int,
    persona_update: PersonaUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a persona"""
    persona = await db.get(Persona, persona_id)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    # Update only provided fields
    update_data = persona_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(persona, key, value)

    persona.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(persona)
    return persona


@app.delete("/api/personas/{persona_id}")
async def delete_persona(persona_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a persona (only if no active bots using it)"""
    persona = await db.get(Persona, persona_id)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    # Check for active bots using this persona
    result = await db.execute(
        select(Bot).where(Bot.persona_id == persona_id, Bot.status == "running")
    )
    active_bots = result.scalars().all()
    if active_bots:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete persona: {len(active_bots)} active bot(s) using it"
        )

    await db.delete(persona)
    await db.commit()
    return {"message": f"Persona '{persona.name}' deleted successfully"}


# ==================== ROOMS ====================

@app.post("/api/rooms", response_model=RoomCreateResponse, status_code=201)
async def create_room_and_spawn_bot(room: RoomCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a room and automatically spawn a bot
    This is the main endpoint to deploy a bot into a video conference
    """
    # Check if room name already exists
    result = await db.execute(select(Room).where(Room.name == room.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"Room with name '{room.name}' already exists")

    # Verify persona exists
    if room.persona_id:
        persona = await db.get(Persona, room.persona_id)
        if not persona:
            raise HTTPException(status_code=404, detail="Persona not found")

    # Create room in database
    new_room = Room(**room.model_dump(), status="active")
    db.add(new_room)
    await db.commit()
    await db.refresh(new_room)

    # Create bot record
    new_bot = Bot(
        room_id=new_room.id,
        persona_id=room.persona_id,
        status="starting"
    )
    db.add(new_bot)
    await db.commit()
    await db.refresh(new_bot)

    # Spawn Docker container
    try:
        container_info = docker_manager.spawn_bot(
            room_name=new_room.name,
            room_url=new_room.room_url,
            persona_id=room.persona_id,
            bot_id=new_bot.id,
            room_id=new_room.id
        )

        # Update bot with container ID
        new_bot.container_id = container_info["container_id"]
        new_bot.status = "running"
        await db.commit()

        return RoomCreateResponse(
            room_id=new_room.id,
            bot_id=new_bot.id,
            container_id=container_info["container_id"],
            status="running",
            message=f"Room '{new_room.name}' created and bot deployed successfully"
        )

    except Exception as e:
        # Update bot status to error
        new_bot.status = "error"
        new_bot.error_message = str(e)
        await db.commit()

        raise HTTPException(status_code=500, detail=f"Failed to spawn bot: {str(e)}")


@app.get("/api/rooms", response_model=List[RoomResponse])
async def list_rooms(
    status: Optional[str] = Query(None, pattern="^(active|inactive)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """List all rooms"""
    query = select(Room)
    if status:
        query = query.where(Room.status == status)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    rooms = result.scalars().all()
    return rooms


@app.get("/api/rooms/{room_id}", response_model=RoomResponse)
async def get_room(room_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific room by ID"""
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@app.put("/api/rooms/{room_id}", response_model=RoomResponse)
async def update_room(
    room_id: int,
    room_update: RoomUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a room"""
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    update_data = room_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(room, key, value)

    await db.commit()
    await db.refresh(room)
    return room


@app.delete("/api/rooms/{room_id}")
async def delete_room(room_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a room and stop all associated bots"""
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # Stop all active bots in this room
    result = await db.execute(select(Bot).where(Bot.room_id == room_id, Bot.status == "running"))
    active_bots = result.scalars().all()

    for bot in active_bots:
        if bot.container_id:
            try:
                docker_manager.stop_bot(bot.container_id)
            except Exception as e:
                print(f"Error stopping bot {bot.id}: {e}")

        bot.status = "stopped"
        bot.stopped_at = datetime.utcnow()

    await db.commit()

    # Delete room (cascade will delete bots and conversations)
    await db.delete(room)
    await db.commit()

    return {"message": f"Room '{room.name}' and {len(active_bots)} bot(s) deleted successfully"}


# ==================== BOTS ====================

@app.get("/api/bots", response_model=List[BotResponse])
async def list_bots(
    status: Optional[str] = Query(None),
    room_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """List all bots"""
    query = select(Bot)
    if status:
        query = query.where(Bot.status == status)
    if room_id:
        query = query.where(Bot.room_id == room_id)
    query = query.offset(skip).limit(limit).order_by(Bot.started_at.desc())

    result = await db.execute(query)
    bots = result.scalars().all()
    return bots


@app.get("/api/bots/{bot_id}", response_model=BotResponse)
async def get_bot(bot_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific bot by ID"""
    bot = await db.get(Bot, bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    return bot


@app.post("/api/bots/{bot_id}/stop", response_model=BotStopResponse)
async def stop_bot(bot_id: int, db: AsyncSession = Depends(get_db)):
    """Stop a running bot"""
    bot = await db.get(Bot, bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")

    if bot.status == "stopped":
        return BotStopResponse(
            bot_id=bot_id,
            status="stopped",
            message="Bot already stopped"
        )

    # Stop Docker container
    if bot.container_id:
        try:
            docker_manager.stop_bot(bot.container_id)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to stop bot: {str(e)}")

    # Update database
    bot.status = "stopped"
    bot.stopped_at = datetime.utcnow()
    await db.commit()

    return BotStopResponse(
        bot_id=bot_id,
        status="stopped",
        message=f"Bot {bot_id} stopped successfully"
    )


@app.get("/api/bots/{bot_id}/logs")
async def get_bot_logs(
    bot_id: int,
    tail: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """Get logs from a bot container"""
    bot = await db.get(Bot, bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")

    if not bot.container_id:
        raise HTTPException(status_code=400, detail="Bot has no container")

    logs = docker_manager.get_bot_logs(bot.container_id, tail=tail)
    return {"bot_id": bot_id, "logs": logs}


# ==================== CONVERSATIONS ====================

@app.get("/api/conversations/{room_id}", response_model=List[ConversationResponse])
async def get_conversation_history(
    room_id: int,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """Get conversation history for a room"""
    # Verify room exists
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    query = (
        select(Conversation)
        .where(Conversation.room_id == room_id)
        .order_by(Conversation.timestamp.desc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    conversations = result.scalars().all()
    return conversations


@app.post("/api/conversations", response_model=ConversationResponse, status_code=201)
async def create_conversation_entry(
    conversation: ConversationCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new conversation entry (used by bots to log messages)"""
    new_conversation = Conversation(**conversation.model_dump())
    db.add(new_conversation)
    await db.commit()
    await db.refresh(new_conversation)
    return new_conversation


@app.delete("/api/conversations/{room_id}")
async def delete_conversation_history(room_id: int, db: AsyncSession = Depends(get_db)):
    """Delete all conversation history for a room"""
    result = await db.execute(delete(Conversation).where(Conversation.room_id == room_id))
    await db.commit()
    return {"message": f"Deleted {result.rowcount} conversation entries"}


# ==================== METRICS ====================

@app.get("/api/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(db: AsyncSession = Depends(get_db)):
    """Get dashboard metrics"""
    total_personas = await db.scalar(select(func.count(Persona.id)))
    total_rooms = await db.scalar(select(func.count(Room.id)))
    active_rooms = await db.scalar(select(func.count(Room.id)).where(Room.status == "active"))
    total_bots = await db.scalar(select(func.count(Bot.id)))
    active_bots = await db.scalar(select(func.count(Bot.id)).where(Bot.status == "running"))
    total_conversations = await db.scalar(select(func.count(Conversation.id)))

    return DashboardMetrics(
        total_personas=total_personas or 0,
        total_rooms=total_rooms or 0,
        active_rooms=active_rooms or 0,
        total_bots=total_bots or 0,
        active_bots=active_bots or 0,
        total_conversations=total_conversations or 0
    )


# ==================== MCP TOOLS ====================

@app.post("/api/mcp/tools", response_model=MCPToolResponse, status_code=201)
async def create_mcp_tool(tool: MCPToolCreate, db: AsyncSession = Depends(get_db)):
    """Create a new MCP tool"""
    # Check if name already exists
    result = await db.execute(select(MCPTool).where(MCPTool.name == tool.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"MCP tool with name '{tool.name}' already exists")

    new_tool = MCPTool(**tool.model_dump())
    db.add(new_tool)
    await db.commit()
    await db.refresh(new_tool)
    return new_tool


@app.get("/api/mcp/tools", response_model=List[MCPToolResponse])
async def list_mcp_tools(db: AsyncSession = Depends(get_db)):
    """List all MCP tools"""
    result = await db.execute(select(MCPTool))
    tools = result.scalars().all()
    return tools


@app.post("/api/mcp/personas/{persona_id}/attach/{tool_id}")
async def attach_tool_to_persona(
    persona_id: int,
    tool_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Attach an MCP tool to a persona"""
    # Verify persona and tool exist
    persona = await db.get(Persona, persona_id)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    tool = await db.get(MCPTool, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="MCP tool not found")

    # Check if already attached
    result = await db.execute(
        select(PersonaMCPTool).where(
            PersonaMCPTool.persona_id == persona_id,
            PersonaMCPTool.mcp_tool_id == tool_id
        )
    )
    if result.scalar_one_or_none():
        return {"message": "Tool already attached to persona"}

    # Create association
    association = PersonaMCPTool(persona_id=persona_id, mcp_tool_id=tool_id)
    db.add(association)
    await db.commit()

    return {"message": f"Tool '{tool.name}' attached to persona '{persona.name}'"}


@app.delete("/api/mcp/personas/{persona_id}/detach/{tool_id}")
async def detach_tool_from_persona(
    persona_id: int,
    tool_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Detach an MCP tool from a persona"""
    result = await db.execute(
        delete(PersonaMCPTool).where(
            PersonaMCPTool.persona_id == persona_id,
            PersonaMCPTool.mcp_tool_id == tool_id
        )
    )
    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Association not found")

    return {"message": "Tool detached from persona"}


# ==================== HEALTH CHECK ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}
