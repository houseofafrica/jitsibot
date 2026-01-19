#!/bin/bash
# JitsiBot Platform - Deployment Script
# Deploy to VPS (OVH 51.91.158.239)

set -e

echo "========================================="
echo "JitsiBot Platform - Deployment Script"
echo "========================================="

# Configuration
VPS_HOST="${VPS_HOST:-51.91.158.239}"
VPS_USER="${VPS_USER:-ubuntu}"
DEPLOY_PATH="/home/$VPS_USER/jitsibot"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo "Please create .env file from .env.example"
    exit 1
fi

echo -e "${GREEN}1. Building Docker images...${NC}"
docker compose build

echo -e "${GREEN}2. Connecting to VPS...${NC}"
ssh -o StrictHostKeyChecking=no $VPS_USER@$VPS_HOST << 'ENDSSH'
    # Create deployment directory
    mkdir -p /home/ubuntu/jitsibot

    # Stop existing containers
    cd /home/ubuntu/jitsibot || exit 0
    if [ -f docker-compose.yml ]; then
        docker compose down
    fi
ENDSSH

echo -e "${GREEN}3. Copying files to VPS...${NC}"
rsync -avz --exclude 'node_modules' --exclude '__pycache__' --exclude '.git' \
    ./ $VPS_USER@$VPS_HOST:$DEPLOY_PATH/

echo -e "${GREEN}4. Starting services on VPS...${NC}"
ssh $VPS_USER@$VPS_HOST << ENDSSH
    cd $DEPLOY_PATH

    # Pull latest images
    docker compose pull postgres || true

    # Build custom images
    docker compose build

    # Start services
    docker compose up -d

    # Show status
    echo ""
    echo "=== Container Status ==="
    docker compose ps

    echo ""
    echo "=== API Logs (last 20 lines) ==="
    docker compose logs --tail=20 api
ENDSSH

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}Deployment completed successfully!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "API URL: http://$VPS_HOST:8000"
echo "Dashboard URL: http://$VPS_HOST:3000"
echo "API Docs: http://$VPS_HOST:8000/docs"
echo ""
echo "To view logs:"
echo "  ssh $VPS_USER@$VPS_HOST 'cd $DEPLOY_PATH && docker compose logs -f'"
echo ""
