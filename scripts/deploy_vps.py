#!/usr/bin/env python3
"""
Script de déploiement JitsiBot sur VPS OVH
- Utilise ssh_helper.py existant
- Vérifie la config avant de déployer
- Ne casse pas Nginx/Traefik/Coolify existants
"""

import sys
import os

# Import du helper SSH existant
sys.path.insert(0, r'E:\programming\_juperso\vps')
from ssh_helper import run_ssh, upload_file

VPS_DEPLOY_PATH = "/home/ubuntu/jitsibot"
LOCAL_BOT_PATH = r"E:\programming\_juperso\jitsibot\BOT"

def print_step(step: str):
    """Afficher une étape"""
    print(f"\n{'='*60}")
    print(f"  {step}")
    print('='*60)

def check_vps_config():
    """Vérifier la configuration VPS existante"""
    print_step("1. Vérification configuration VPS")

    # Vérifier Docker
    print("🐳 Vérification Docker...")
    out, _, code = run_ssh("docker --version", print_output=False)
    if code == 0:
        print(f"  ✅ Docker: {out.strip()}")
    else:
        print("  ❌ Docker non installé")
        return False

    # Vérifier Docker Compose
    out, _, code = run_ssh("docker compose version", print_output=False)
    if code == 0:
        print(f"  ✅ Docker Compose: {out.strip()}")
    else:
        print("  ❌ Docker Compose non installé")
        return False

    # Vérifier réseaux Docker
    print("\n🌐 Réseaux Docker existants:")
    out, _, _ = run_ssh("docker network ls", print_output=False)
    networks = out.strip().split('\n')[1:]  # Skip header
    for net in networks:
        net_name = net.split()[1]
        print(f"  - {net_name}")

    # Vérifier que coolify et meet.jitsi existent
    if 'coolify' in out:
        print("  ✅ Réseau 'coolify' existe (Traefik)")
    else:
        print("  ⚠️  Réseau 'coolify' non trouvé")

    if 'meet.jitsi' in out or 'jitsi' in out:
        print("  ✅ Réseau Jitsi existe")
    else:
        print("  ⚠️  Réseau 'meet.jitsi' non trouvé")

    # Vérifier Traefik
    print("\n🚦 Vérification Traefik...")
    out, _, code = run_ssh("docker ps | grep traefik", print_output=False)
    if code == 0 and out:
        print("  ✅ Traefik running")
    else:
        print("  ⚠️  Traefik non détecté")

    # Vérifier ports utilisés
    print("\n🔌 Ports utilisés:")
    out, _, _ = run_ssh("sudo netstat -tulpn | grep LISTEN | grep -E ':(80|443|8000|3000)'", print_output=False)
    if out:
        for line in out.strip().split('\n'):
            print(f"  {line}")

    print("\n✅ Vérification terminée")
    return True

def backup_existing():
    """Sauvegarder déploiement existant si présent"""
    print_step("2. Sauvegarde déploiement existant (si présent)")

    out, _, code = run_ssh(f"test -d {VPS_DEPLOY_PATH} && echo 'exists' || echo 'not found'", print_output=False)

    if 'exists' in out:
        print(f"📦 Dossier {VPS_DEPLOY_PATH} existe déjà")
        timestamp = run_ssh("date +%Y%m%d_%H%M%S", print_output=False)[0].strip()
        backup_path = f"{VPS_DEPLOY_PATH}_backup_{timestamp}"

        print(f"   Sauvegarde vers: {backup_path}")
        run_ssh(f"cp -r {VPS_DEPLOY_PATH} {backup_path}")
        print("   ✅ Sauvegarde créée")
    else:
        print("   ℹ️  Pas de déploiement existant")

def deploy_files():
    """Déployer les fichiers sur le VPS"""
    print_step("3. Déploiement des fichiers")

    # Créer dossier de déploiement
    print(f"📁 Création dossier: {VPS_DEPLOY_PATH}")
    run_ssh(f"mkdir -p {VPS_DEPLOY_PATH}")

    # Upload docker-compose.prod.yml
    print("📤 Upload docker-compose.prod.yml...")
    upload_file(
        f"{LOCAL_BOT_PATH}/docker-compose.prod.yml",
        f"{VPS_DEPLOY_PATH}/docker-compose.yml"
    )

    # Upload .env (si existe)
    env_local = f"{LOCAL_BOT_PATH}/.env"
    if os.path.exists(env_local):
        print("📤 Upload .env...")
        upload_file(env_local, f"{VPS_DEPLOY_PATH}/.env")
    else:
        print("⚠️  .env non trouvé localement")
        print("   Créer sur VPS manuellement ou copier .env.example")

    # Upload scripts
    print("📤 Upload scripts/init_db.sql...")
    run_ssh(f"mkdir -p {VPS_DEPLOY_PATH}/scripts")
    upload_file(
        f"{LOCAL_BOT_PATH}/scripts/init_db.sql",
        f"{VPS_DEPLOY_PATH}/scripts/init_db.sql"
    )

    print("\n✅ Fichiers déployés")

def build_images():
    """Build les images Docker sur le VPS"""
    print_step("4. Build des images Docker")

    # Upload Dockerfiles et code source
    print("📤 Upload code API...")
    run_ssh(f"mkdir -p {VPS_DEPLOY_PATH}/api")

    # Pour l'instant on va juste upload les Dockerfiles
    # TODO: Upload tout le code source (ou utiliser git clone)

    print("\n⚠️  IMPORTANT:")
    print("   Les images doivent être buildées sur le VPS")
    print("   Méthode recommandée: git clone sur le VPS")
    print(f"   Commandes à exécuter sur VPS:")
    print(f"     cd {VPS_DEPLOY_PATH}")
    print(f"     # Copier tout le code ou git clone")
    print(f"     docker compose build")

def start_services():
    """Démarrer les services"""
    print_step("5. Démarrage des services")

    print("🚀 Lancement docker compose...")
    print(f"   Commande: cd {VPS_DEPLOY_PATH} && docker compose up -d")

    # Pour l'instant on ne lance pas automatiquement
    # L'utilisateur doit valider manuellement
    print("\n⚠️  Démarrage MANUEL requis:")
    print(f"   ssh ubuntu@51.91.158.239")
    print(f"   cd {VPS_DEPLOY_PATH}")
    print(f"   docker compose up -d")

def verify_deployment():
    """Vérifier le déploiement"""
    print_step("6. Vérification déploiement")

    print("🔍 Vérification containers...")
    out, _, _ = run_ssh("docker ps | grep jitsibot")

    if out:
        print("✅ Containers JitsiBot running:")
        print(out)
    else:
        print("⚠️  Aucun container JitsiBot détecté")

    print("\n📊 Status:")
    run_ssh(f"cd {VPS_DEPLOY_PATH} && docker compose ps")

def main():
    """Main"""
    print("="*60)
    print(" JitsiBot - Déploiement VPS OVH")
    print("="*60)

    # Support pour --yes flag
    auto_confirm = '--yes' in sys.argv or '-y' in sys.argv

    try:
        # Étape 1: Vérifier config VPS
        if not check_vps_config():
            print("\n❌ Configuration VPS invalide")
            print("   Vérifier Docker et réseaux")
            return 1

        # Demander confirmation (sauf si --yes)
        if not auto_confirm:
            print("\n" + "="*60)
            response = input("Continuer le déploiement ? (y/N): ")
            if response.lower() != 'y':
                print("❌ Déploiement annulé")
                return 0
        else:
            print("\n✅ Auto-confirmation activée (--yes)")
            print("   Déploiement en cours...")

        # Étape 2: Backup
        backup_existing()

        # Étape 3: Deploy files
        deploy_files()

        # Étape 4: Build images (instructions)
        build_images()

        # Étape 5: Start services (manuel)
        start_services()

        print("\n" + "="*60)
        print("✅ Déploiement préparé avec succès !")
        print("="*60)
        print("\nProchaines étapes MANUELLES:")
        print("1. SSH vers le VPS")
        print("2. cd /home/ubuntu/jitsibot")
        print("3. Vérifier/éditer .env")
        print("4. git clone ou copier le code source complet")
        print("5. docker compose build")
        print("6. docker compose up -d")
        print("\nDomaines:")
        print("  API: https://api.visio.mindtoreal.com")
        print("  Dashboard: https://admin.visio.mindtoreal.com")
        print("")

        return 0

    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
