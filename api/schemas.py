"""
Pydantic schemas for request/response validation
JitsiBot Platform API
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# ==================== PERSONA SCHEMAS ====================

class PersonaBase(BaseModel):
    """Base schema for Persona"""
    name: str = Field(..., min_length=1, max_length=100, description="Nom unique de la persona")
    description: Optional[str] = Field(None, description="Description courte de la persona")
    system_prompt: str = Field(..., min_length=10, description="Instructions système pour le LLM")
    voice_id: str = Field("21m00Tcm4TlvDq8ikWAM", description="ElevenLabs voice ID")
    language: str = Field("fr-FR", pattern="^[a-z]{2}-[A-Z]{2}$", description="Code langue (ex: fr-FR, en-US)")
    temperature: float = Field(0.7, ge=0.0, le=1.0, description="Température LLM (0-1)")


class PersonaCreate(PersonaBase):
    """Schema for creating a new persona"""
    pass


class PersonaUpdate(BaseModel):
    """Schema for updating a persona (all fields optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    system_prompt: Optional[str] = Field(None, min_length=10)
    voice_id: Optional[str] = None
    language: Optional[str] = Field(None, pattern="^[a-z]{2}-[A-Z]{2}$")
    temperature: Optional[float] = Field(None, ge=0.0, le=1.0)


class PersonaResponse(PersonaBase):
    """Schema for persona response"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== ROOM SCHEMAS ====================

class RoomBase(BaseModel):
    """Base schema for Room"""
    name: str = Field(..., min_length=1, max_length=100, description="Nom unique de la room")
    platform: str = Field("daily", pattern="^(daily|jitsi)$", description="Plateforme (daily ou jitsi)")
    room_url: str = Field(..., description="URL de la room Daily.co ou Jitsi")
    persona_id: Optional[int] = Field(None, description="ID de la persona à utiliser")


class RoomCreate(RoomBase):
    """Schema for creating a new room"""
    pass


class RoomUpdate(BaseModel):
    """Schema for updating a room"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    platform: Optional[str] = Field(None, pattern="^(daily|jitsi)$")
    room_url: Optional[str] = None
    persona_id: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(active|inactive)$")


class RoomResponse(RoomBase):
    """Schema for room response"""
    id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== BOT SCHEMAS ====================

class BotBase(BaseModel):
    """Base schema for Bot"""
    room_id: int
    persona_id: Optional[int] = None


class BotCreate(BotBase):
    """Schema for creating/spawning a bot"""
    pass


class BotResponse(BotBase):
    """Schema for bot response"""
    id: int
    container_id: Optional[str] = None
    status: str
    started_at: datetime
    stopped_at: Optional[datetime] = None
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ==================== CONVERSATION SCHEMAS ====================

class ConversationBase(BaseModel):
    """Base schema for Conversation"""
    speaker_name: Optional[str] = None
    speaker_type: str = Field(..., pattern="^(user|bot)$", description="Type de speaker (user ou bot)")
    message_text: str = Field(..., min_length=1, description="Texte du message")


class ConversationCreate(ConversationBase):
    """Schema for creating a conversation entry"""
    bot_id: int
    room_id: int


class ConversationResponse(ConversationBase):
    """Schema for conversation response"""
    id: int
    bot_id: int
    room_id: int
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== MCP TOOL SCHEMAS ====================

class MCPToolBase(BaseModel):
    """Base schema for MCP Tool"""
    name: str = Field(..., min_length=1, max_length=100, description="Nom unique de l'outil")
    description: Optional[str] = None
    tool_type: str = Field(..., description="Type d'outil (web_search, calendar, etc.)")
    config: Optional[dict] = Field(default_factory=dict, description="Configuration JSON de l'outil")


class MCPToolCreate(MCPToolBase):
    """Schema for creating an MCP tool"""
    pass


class MCPToolResponse(MCPToolBase):
    """Schema for MCP tool response"""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== SPECIAL RESPONSE SCHEMAS ====================

class RoomCreateResponse(BaseModel):
    """Response when creating a room and spawning bot"""
    room_id: int
    bot_id: int
    container_id: str
    status: str
    message: str


class BotStopResponse(BaseModel):
    """Response when stopping a bot"""
    bot_id: int
    status: str
    message: str


class DashboardMetrics(BaseModel):
    """Dashboard metrics response"""
    total_personas: int
    total_rooms: int
    active_rooms: int
    total_bots: int
    active_bots: int
    total_conversations: int


class ConversationExportResponse(BaseModel):
    """Response for conversation export"""
    format: str
    count: int
    data: str  # JSON string, CSV string, or TXT content
