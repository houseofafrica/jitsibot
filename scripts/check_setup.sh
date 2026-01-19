#!/bin/bash
# Script de vérification Phase 1
# Vérifie que tous les fichiers nécessaires sont présents

set -e

echo "========================================="
echo "Vérification Setup Phase 1"
echo "========================================="
echo ""

ERRORS=0

# Function pour vérifier fichier
check_file() {
    if [ -f "$1" ]; then
        echo "✅ $1"
    else
        echo "❌ MANQUANT: $1"
        ((ERRORS++))
    fi
}

# Function pour vérifier dossier
check_dir() {
    if [ -d "$1" ]; then
        echo "✅ $1/"
    else
        echo "❌ MANQUANT: $1/"
        ((ERRORS++))
    fi
}

echo "📁 Vérification structure dossiers..."
check_dir "api"
check_dir "bot"
check_dir "dashboard"
check_dir "scripts"
echo ""

echo "📄 Vérification fichiers API..."
check_file "api/main.py"
check_file "api/models.py"
check_file "api/database.py"
check_file "api/schemas.py"
check_file "api/docker_manager.py"
check_file "api/requirements.txt"
check_file "api/Dockerfile"
check_file "api/tests/test_api.py"
echo ""

echo "🤖 Vérification fichiers Bot..."
check_file "bot/bot.py"
check_file "bot/services/groq_stt.py"
check_file "bot/services/gemini_llm.py"
check_file "bot/services/elevenlabs_tts.py"
check_file "bot/requirements.txt"
check_file "bot/Dockerfile"
echo ""

echo "🎨 Vérification fichiers Dashboard..."
check_file "dashboard/package.json"
check_file "dashboard/vite.config.js"
check_file "dashboard/src/App.jsx"
check_file "dashboard/src/main.jsx"
check_file "dashboard/src/pages/Dashboard.jsx"
check_file "dashboard/src/pages/Personas.jsx"
check_file "dashboard/src/pages/Rooms.jsx"
check_file "dashboard/src/pages/Bots.jsx"
check_file "dashboard/src/pages/Analytics.jsx"
check_file "dashboard/src/api/client.js"
check_file "dashboard/Dockerfile"
check_file "dashboard/nginx.conf"
echo ""

echo "⚙️  Vérification fichiers configuration..."
check_file "docker-compose.yml"
check_file ".env.example"
check_file ".gitignore"
check_file "start.sh"
check_file "scripts/init_db.sql"
check_file "scripts/deploy.sh"
echo ""

echo "🔑 Vérification .env..."
if [ -f ".env" ]; then
    echo "✅ .env existe"

    # Vérifier les variables
    if grep -q "DB_PASSWORD=" .env && ! grep -q "DB_PASSWORD=your_secure_password_here" .env; then
        echo "  ✅ DB_PASSWORD configuré"
    else
        echo "  ⚠️  DB_PASSWORD non configuré"
        ((ERRORS++))
    fi

    if grep -q "DAILY_API_KEY=" .env && ! grep -q "DAILY_API_KEY=your_daily_api_key" .env; then
        echo "  ✅ DAILY_API_KEY configuré"
    else
        echo "  ⚠️  DAILY_API_KEY non configuré"
        ((ERRORS++))
    fi

    if grep -q "GOOGLE_API_KEY=" .env && ! grep -q "GOOGLE_API_KEY=your_gemini_api_key" .env; then
        echo "  ✅ GOOGLE_API_KEY configuré"
    else
        echo "  ⚠️  GOOGLE_API_KEY non configuré"
        ((ERRORS++))
    fi

    if grep -q "GROQ_API_KEY=" .env && ! grep -q "GROQ_API_KEY=your_groq_api_key" .env; then
        echo "  ✅ GROQ_API_KEY configuré"
    else
        echo "  ⚠️  GROQ_API_KEY non configuré"
        ((ERRORS++))
    fi

    if grep -q "ELEVENLABS_API_KEY=" .env && ! grep -q "ELEVENLABS_API_KEY=your_elevenlabs_api_key" .env; then
        echo "  ✅ ELEVENLABS_API_KEY configuré"
    else
        echo "  ⚠️  ELEVENLABS_API_KEY non configuré"
        ((ERRORS++))
    fi
else
    echo "❌ .env n'existe pas"
    echo "   Créer avec: cp .env.example .env"
    ((ERRORS++))
fi
echo ""

echo "🐳 Vérification Docker..."
if command -v docker &> /dev/null; then
    echo "✅ Docker installé"
    docker --version
else
    echo "❌ Docker non installé"
    ((ERRORS++))
fi

if command -v docker &> /dev/null && docker compose version &> /dev/null; then
    echo "✅ Docker Compose installé"
    docker compose version
else
    echo "❌ Docker Compose non installé"
    ((ERRORS++))
fi

if docker ps &> /dev/null; then
    echo "✅ Docker daemon running"
else
    echo "❌ Docker daemon non démarré"
    ((ERRORS++))
fi
echo ""

echo "🖼️  Vérification image bot..."
if docker images | grep -q pipecat-bot; then
    echo "✅ Image pipecat-bot:latest existe"
else
    echo "⚠️  Image pipecat-bot:latest non trouvée"
    echo "   Build avec: cd bot && docker build -t pipecat-bot:latest ."
fi
echo ""

echo "========================================="
if [ $ERRORS -eq 0 ]; then
    echo "✅ Tous les checks passent !"
    echo "========================================="
    echo ""
    echo "Prochaines étapes:"
    echo "1. Si .env n'est pas configuré: éditer .env avec vos API keys"
    echo "2. Si image bot manquante: cd bot && docker build -t pipecat-bot:latest ."
    echo "3. Lancer les services: ./start.sh"
    echo ""
    exit 0
else
    echo "❌ $ERRORS erreur(s) trouvée(s)"
    echo "========================================="
    echo ""
    echo "Corrigez les erreurs ci-dessus avant de continuer"
    echo ""
    exit 1
fi
