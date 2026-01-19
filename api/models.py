"""
SQLAlchemy ORM Models for JitsiBot Platform
Database: PostgreSQL
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, TIMESTAMP, ForeignKey, JSON
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


class Persona(Base):
    """Persona model - Reusable bot configurations"""
    __tablename__ = "personas"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    system_prompt = Column(Text, nullable=False)
    voice_id = Column(String(50), default="21m00Tcm4TlvDq8ikWAM")
    language = Column(String(10), default="fr-FR")
    temperature = Column(Float, default=0.7)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    rooms = relationship("Room", back_populates="persona")
    bots = relationship("Bot", back_populates="persona")
    mcp_tools = relationship("PersonaMCPTool", back_populates="persona")

    def __repr__(self):
        return f"<Persona(id={self.id}, name='{self.name}')>"


class Room(Base):
    """Room model - Video conference rooms"""
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    platform = Column(String(20), default="daily")  # 'daily' or 'jitsi'
    room_url = Column(Text, nullable=False)
    persona_id = Column(Integer, ForeignKey("personas.id", ondelete="SET NULL"))
    status = Column(String(20), default="inactive", index=True)  # 'active', 'inactive'
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    persona = relationship("Persona", back_populates="rooms")
    bots = relationship("Bot", back_populates="room", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="room", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Room(id={self.id}, name='{self.name}', status='{self.status}')>"


class Bot(Base):
    """Bot model - Active bot instances (Docker containers)"""
    __tablename__ = "bots"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"))
    persona_id = Column(Integer, ForeignKey("personas.id", ondelete="SET NULL"))
    container_id = Column(String(100), unique=True)
    status = Column(String(20), default="starting", index=True)  # 'starting', 'running', 'stopped', 'error'
    started_at = Column(TIMESTAMP, default=datetime.utcnow)
    stopped_at = Column(TIMESTAMP)
    error_message = Column(Text)

    # Relationships
    room = relationship("Room", back_populates="bots")
    persona = relationship("Persona", back_populates="bots")
    conversations = relationship("Conversation", back_populates="bot", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Bot(id={self.id}, room_id={self.room_id}, status='{self.status}')>"


class Conversation(Base):
    """Conversation model - Message history"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(Integer, ForeignKey("bots.id", ondelete="CASCADE"))
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"))
    speaker_name = Column(String(100))
    speaker_type = Column(String(10), nullable=False)  # 'user' or 'bot'
    message_text = Column(Text, nullable=False)
    timestamp = Column(TIMESTAMP, default=datetime.utcnow, index=True)

    # Relationships
    bot = relationship("Bot", back_populates="conversations")
    room = relationship("Room", back_populates="conversations")

    def __repr__(self):
        return f"<Conversation(id={self.id}, speaker_type='{self.speaker_type}', timestamp={self.timestamp})>"


class MCPTool(Base):
    """MCP Tool model - External tools (Model Context Protocol)"""
    __tablename__ = "mcp_tools"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    tool_type = Column(String(50), nullable=False)  # 'web_search', 'calendar', 'crm', etc.
    config = Column(JSON)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    personas = relationship("PersonaMCPTool", back_populates="mcp_tool")

    def __repr__(self):
        return f"<MCPTool(id={self.id}, name='{self.name}', type='{self.tool_type}')>"


class PersonaMCPTool(Base):
    """Association table for Persona ↔ MCP Tools (many-to-many)"""
    __tablename__ = "persona_mcp_tools"

    persona_id = Column(Integer, ForeignKey("personas.id", ondelete="CASCADE"), primary_key=True)
    mcp_tool_id = Column(Integer, ForeignKey("mcp_tools.id", ondelete="CASCADE"), primary_key=True)

    # Relationships
    persona = relationship("Persona", back_populates="mcp_tools")
    mcp_tool = relationship("MCPTool", back_populates="personas")

    def __repr__(self):
        return f"<PersonaMCPTool(persona_id={self.persona_id}, tool_id={self.mcp_tool_id})>"
