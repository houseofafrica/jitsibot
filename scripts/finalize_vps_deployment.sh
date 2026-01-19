#!/bin/bash
# Script de finalisation du déploiement JitsiBot sur VPS
# À exécuter sur le VPS après deploy_vps.py

set -e  # Exit on error

echo "============================================================"
echo " JitsiBot - Finalisation Déploiement VPS"
echo "============================================================"

cd /home/ubuntu/jitsibot

# Étape 1: Créer .env
echo ""
echo "============================================================"
echo "  1. Configuration .env"
echo "============================================================"

if [ ! -f .env ]; then
    echo "⚠️  .env n'existe pas, création..."
    cat > .env << 'EOL'
# Database
DATABASE_URL=postgresql+asyncpg://jitsibot:CHANGEME_DB_PASSWORD@postgres:5432/jitsibot_db
DB_PASSWORD=CHANGEME_DB_PASSWORD

# Daily.co
DAILY_API_KEY=CHANGEME_DAILY_API_KEY

# AI Services
GOOGLE_API_KEY=CHANGEME_GEMINI_API_KEY
GROQ_API_KEY=CHANGEME_GROQ_API_KEY
ELEVENLABS_API_KEY=CHANGEME_ELEVENLABS_API_KEY

# Bot Defaults
DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
DEFAULT_LANGUAGE=fr-FR
DEFAULT_TEMPERATURE=0.7

# VPS
VPS_HOST=51.91.158.239
EOL
    echo "✅ .env créé"
    echo ""
    echo "⚠️  IMPORTANT: Éditer .env et remplacer les CHANGEME_* par vos vraies API keys:"
    echo "   nano .env"
    echo ""
    read -p "Appuyer sur Entrée après avoir édité .env..."
else
    echo "✅ .env existe déjà"
fi

# Étape 2: Copier le code source
echo ""
echo "============================================================"
echo "  2. Code source"
echo "============================================================"

if [ ! -d "api" ] || [ ! -d "bot" ] || [ ! -d "dashboard" ]; then
    echo "⚠️  Code source manquant"
    echo ""
    echo "Option 1: Git clone (recommandé)"
    echo "  cd /home/ubuntu"
    echo "  git clone https://github.com/VOTRE_USERNAME/jitsibot.git jitsibot_src"
    echo "  cp -r jitsibot_src/BOT/* /home/ubuntu/jitsibot/"
    echo ""
    echo "Option 2: Upload manuel"
    echo "  Depuis Windows:"
    echo "  scp -r E:\\programming\\_juperso\\jitsibot\\BOT\\api ubuntu@51.91.158.239:/home/ubuntu/jitsibot/"
    echo "  scp -r E:\\programming\\_juperso\\jitsibot\\BOT\\bot ubuntu@51.91.158.239:/home/ubuntu/jitsibot/"
    echo "  scp -r E:\\programming\\_juperso\\jitsibot\\BOT\\dashboard ubuntu@51.91.158.239:/home/ubuntu/jitsibot/"
    echo ""
    read -p "Appuyer sur Entrée après avoir copié le code source..."
else
    echo "✅ Code source présent (api, bot, dashboard)"
fi

# Étape 3: Build images
echo ""
echo "============================================================"
echo "  3. Build des images Docker"
echo "============================================================"

echo "🐳 Build en cours (peut prendre 5-10 minutes)..."
docker compose build

echo "✅ Images buildées avec succès"

# Étape 4: Démarrer services
echo ""
echo "============================================================"
echo "  4. Démarrage des services"
echo "============================================================"

echo "🚀 Lancement docker compose up -d..."
docker compose up -d

echo ""
echo "⏳ Attente démarrage des services (15 secondes)..."
sleep 15

# Étape 5: Vérification
echo ""
echo "============================================================"
echo "  5. Vérification"
echo "============================================================"

echo "📊 Status containers:"
docker compose ps

echo ""
echo "🔍 Logs API (dernières 20 lignes):"
docker compose logs --tail=20 api

echo ""
echo "🔍 Logs PostgreSQL (dernières 10 lignes):"
docker compose logs --tail=10 postgres

# Étape 6: Test endpoints
echo ""
echo "============================================================"
echo "  6. Test des endpoints"
echo "============================================================"

echo "🧪 Test API health..."
if curl -s -f https://api.visio.mindtoreal.com/health > /dev/null 2>&1; then
    echo "✅ API répond sur https://api.visio.mindtoreal.com/health"
else
    echo "⚠️  API ne répond pas encore (normal si premier démarrage)"
    echo "   Vérifier les logs: docker compose logs -f api"
fi

echo ""
echo "🧪 Test Dashboard..."
if curl -s -f https://admin.visio.mindtoreal.com > /dev/null 2>&1; then
    echo "✅ Dashboard répond sur https://admin.visio.mindtoreal.com"
else
    echo "⚠️  Dashboard ne répond pas encore"
    echo "   Vérifier les logs: docker compose logs -f dashboard"
fi

# Récapitulatif final
echo ""
echo "============================================================"
echo "✅ DÉPLOIEMENT TERMINÉ !"
echo "============================================================"
echo ""
echo "🌐 URLs:"
echo "  API:       https://api.visio.mindtoreal.com"
echo "  Dashboard: https://admin.visio.mindtoreal.com"
echo "  Docs API:  https://api.visio.mindtoreal.com/docs"
echo ""
echo "📝 Commandes utiles:"
echo "  docker compose ps                  # Status"
echo "  docker compose logs -f api         # Logs API"
echo "  docker compose logs -f postgres    # Logs DB"
echo "  docker compose restart api         # Restart API"
echo "  docker compose down                # Tout arrêter"
echo ""
echo "🔧 Troubleshooting:"
echo "  1. Si API ne démarre pas:"
echo "     docker compose logs api"
echo "     Vérifier .env (API keys valides)"
echo ""
echo "  2. Si PostgreSQL ne démarre pas:"
echo "     docker compose logs postgres"
echo "     Vérifier DB_PASSWORD dans .env"
echo ""
echo "  3. Si Dashboard ne charge pas:"
echo "     docker compose logs dashboard"
echo "     Vérifier VITE_API_URL dans dashboard/Dockerfile"
echo ""
