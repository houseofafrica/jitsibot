-- JitsiBot Platform - PostgreSQL Schema
-- Database: jitsibot_db
-- Version: 1.0
-- Date: 2026-01-19

-- Table: personas (configurations réutilisables de bots)
CREATE TABLE IF NOT EXISTS personas (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    system_prompt TEXT NOT NULL,
    voice_id VARCHAR(50) DEFAULT '21m00Tcm4TlvDq8ikWAM',
    language VARCHAR(10) DEFAULT 'fr-FR',
    temperature FLOAT DEFAULT 0.7,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table: rooms (salles de visioconférence)
CREATE TABLE IF NOT EXISTS rooms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    platform VARCHAR(20) DEFAULT 'daily',  -- 'daily' ou 'jitsi'
    room_url TEXT NOT NULL,
    persona_id INTEGER REFERENCES personas(id) ON DELETE SET NULL,
    status VARCHAR(20) DEFAULT 'inactive',  -- 'active' ou 'inactive'
    created_at TIMESTAMP DEFAULT NOW()
);

-- Table: bots (instances actives de bots)
CREATE TABLE IF NOT EXISTS bots (
    id SERIAL PRIMARY KEY,
    room_id INTEGER REFERENCES rooms(id) ON DELETE CASCADE,
    persona_id INTEGER REFERENCES personas(id) ON DELETE SET NULL,
    container_id VARCHAR(100) UNIQUE,
    status VARCHAR(20) DEFAULT 'starting',  -- 'starting', 'running', 'stopped', 'error'
    started_at TIMESTAMP DEFAULT NOW(),
    stopped_at TIMESTAMP,
    error_message TEXT
);

-- Table: conversations (historique des messages)
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    bot_id INTEGER REFERENCES bots(id) ON DELETE CASCADE,
    room_id INTEGER REFERENCES rooms(id) ON DELETE CASCADE,
    speaker_name VARCHAR(100),
    speaker_type VARCHAR(10) NOT NULL,  -- 'user' ou 'bot'
    message_text TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Table: mcp_tools (outils MCP - Model Context Protocol)
CREATE TABLE IF NOT EXISTS mcp_tools (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    tool_type VARCHAR(50) NOT NULL,  -- 'web_search', 'calendar', 'crm', etc.
    config JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Table: persona_mcp_tools (association many-to-many personas ↔ outils MCP)
CREATE TABLE IF NOT EXISTS persona_mcp_tools (
    persona_id INTEGER REFERENCES personas(id) ON DELETE CASCADE,
    mcp_tool_id INTEGER REFERENCES mcp_tools(id) ON DELETE CASCADE,
    PRIMARY KEY (persona_id, mcp_tool_id)
);

-- Index pour performance
CREATE INDEX IF NOT EXISTS idx_conversations_bot ON conversations(bot_id);
CREATE INDEX IF NOT EXISTS idx_conversations_room ON conversations(room_id);
CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_bots_status ON bots(status);
CREATE INDEX IF NOT EXISTS idx_bots_room ON bots(room_id);

-- Fonction pour mise à jour automatique de updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger pour personas
CREATE TRIGGER update_personas_updated_at
    BEFORE UPDATE ON personas
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Données de démonstration (optionnel - commenté par défaut)
-- INSERT INTO personas (name, description, system_prompt, voice_id, language, temperature) VALUES
-- ('Assistant Commercial', 'Bot commercial pour démos clients', 'Tu es un assistant commercial expert...', '21m00Tcm4TlvDq8ikWAM', 'fr-FR', 0.7),
-- ('Support Technique', 'Bot support technique 24/7', 'Tu es un expert en support technique...', 'pNInz6obpgDQGcFmaJgB', 'fr-FR', 0.6);

COMMENT ON TABLE personas IS 'Configurations réutilisables de bots IA avec différentes personnalités';
COMMENT ON TABLE rooms IS 'Salles de visioconférence (Daily.co ou Jitsi)';
COMMENT ON TABLE bots IS 'Instances actives de bots (containers Docker)';
COMMENT ON TABLE conversations IS 'Historique complet des conversations';
COMMENT ON TABLE mcp_tools IS 'Outils externes MCP disponibles';
COMMENT ON TABLE persona_mcp_tools IS 'Association personas ↔ outils MCP';
