#!/usr/bin/env python3
"""
Upload le code source (api, bot, dashboard) sur le VPS
Utilise ssh_helper.py existant
"""

import sys
import os
from pathlib import Path

# Import du helper SSH existant
sys.path.insert(0, r'E:\programming\_juperso\vps')
from ssh_helper import upload_file, run_ssh

VPS_DEPLOY_PATH = "/home/ubuntu/jitsibot"
LOCAL_BOT_PATH = r"E:\programming\_juperso\jitsibot\BOT"

def upload_directory(local_dir: str, remote_dir: str, pattern: str = "*"):
    """
    Upload récursif d'un dossier
    Note: ssh_helper ne supporte pas rsync, on va devoir upload fichier par fichier
    """
    local_path = Path(local_dir)

    if not local_path.exists():
        print(f"  ❌ {local_dir} n'existe pas")
        return False

    print(f"📤 Upload {local_path.name}/ ...")

    # Créer le dossier distant
    run_ssh(f"mkdir -p {remote_dir}", print_output=False)

    # Lister tous les fichiers
    files = []
    for ext in ['*.py', '*.txt', '*.json', '*.jsx', '*.js', '*.html', '*.css', '*.md']:
        files.extend(local_path.rglob(ext))

    total = len(files)
    if total == 0:
        print(f"  ⚠️  Aucun fichier trouvé dans {local_dir}")
        return True

    print(f"  {total} fichiers à uploader...")

    uploaded = 0
    for file_path in files:
        try:
            # Calculer le chemin relatif
            rel_path = file_path.relative_to(local_path)
            remote_file = f"{remote_dir}/{rel_path}".replace('\\', '/')

            # Créer le dossier parent distant si nécessaire
            remote_parent = '/'.join(remote_file.split('/')[:-1])
            run_ssh(f"mkdir -p {remote_parent}", print_output=False)

            # Upload le fichier
            upload_file(str(file_path), remote_file)
            uploaded += 1

            # Progress
            if uploaded % 10 == 0 or uploaded == total:
                print(f"  {uploaded}/{total} fichiers uploadés...", end='\r')

        except Exception as e:
            print(f"\n  ⚠️  Erreur upload {file_path.name}: {e}")

    print(f"\n  ✅ {uploaded}/{total} fichiers uploadés")
    return True

def main():
    """Main"""
    print("="*60)
    print(" JitsiBot - Upload Code Source vers VPS")
    print("="*60)

    try:
        # Upload API
        print("\n" + "="*60)
        print("  1. Upload API")
        print("="*60)
        upload_directory(
            f"{LOCAL_BOT_PATH}/api",
            f"{VPS_DEPLOY_PATH}/api"
        )

        # Upload Bot
        print("\n" + "="*60)
        print("  2. Upload Bot")
        print("="*60)
        upload_directory(
            f"{LOCAL_BOT_PATH}/bot",
            f"{VPS_DEPLOY_PATH}/bot"
        )

        # Upload Dashboard
        print("\n" + "="*60)
        print("  3. Upload Dashboard")
        print("="*60)
        upload_directory(
            f"{LOCAL_BOT_PATH}/dashboard",
            f"{VPS_DEPLOY_PATH}/dashboard"
        )

        # Upload Dockerfiles
        print("\n" + "="*60)
        print("  4. Upload Dockerfiles")
        print("="*60)

        dockerfiles = [
            "api/Dockerfile",
            "api/requirements.txt",
            "api/requirements-dev.txt",
            "bot/Dockerfile",
            "bot/requirements.txt",
            "dashboard/Dockerfile",
            "dashboard/package.json",
            "dashboard/package-lock.json",
            "dashboard/vite.config.js"
        ]

        for dockerfile in dockerfiles:
            local_file = f"{LOCAL_BOT_PATH}/{dockerfile}"
            if os.path.exists(local_file):
                remote_file = f"{VPS_DEPLOY_PATH}/{dockerfile}".replace('\\', '/')
                print(f"  📤 {dockerfile}")
                upload_file(local_file, remote_file)
            else:
                print(f"  ⚠️  {dockerfile} introuvable (ignoré)")

        print("\n" + "="*60)
        print("✅ Upload terminé !")
        print("="*60)
        print("\nProchaines étapes:")
        print("1. SSH vers le VPS:")
        print("   ssh ubuntu@51.91.158.239")
        print("")
        print("2. Éditer le .env:")
        print("   cd /home/ubuntu/jitsibot")
        print("   nano .env")
        print("   (Remplacer les CHANGEME_* par vos API keys)")
        print("")
        print("3. Build et démarrer:")
        print("   docker compose build")
        print("   docker compose up -d")
        print("")
        print("4. Vérifier:")
        print("   docker compose ps")
        print("   docker compose logs -f api")
        print("")

        return 0

    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
