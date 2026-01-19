"""
Docker Manager for JitsiBot Platform
Handles spawning and managing bot containers
"""
import os
import docker
from docker.errors import DockerException, NotFound
from typing import Dict, Optional


class DockerManager:
    """Manages Docker containers for bot instances"""

    def __init__(self):
        """Initialize Docker client"""
        try:
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
        except DockerException as e:
            raise RuntimeError(f"Failed to connect to Docker daemon: {e}")

    def spawn_bot(
        self,
        room_name: str,
        room_url: str,
        persona_id: int,
        bot_id: int,
        room_id: int
    ) -> Dict[str, str]:
        """
        Spawn a new bot container

        Args:
            room_name: Name of the room (used for container name)
            room_url: Daily.co or Jitsi room URL
            persona_id: ID of the persona to use
            bot_id: ID of the bot record in database
            room_id: ID of the room record in database

        Returns:
            dict: Container info (container_id, status, etc.)

        Raises:
            DockerException: If container creation fails
        """
        container_name = f"bot-{room_name}"

        # Environment variables for the bot container
        env_vars = {
            "ROOM_URL": room_url,
            "PERSONA_ID": str(persona_id),
            "BOT_ID": str(bot_id),
            "ROOM_ID": str(room_id),
            "DATABASE_URL": os.getenv("DATABASE_URL"),
            "DAILY_API_KEY": os.getenv("DAILY_API_KEY"),
            "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
            "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
            "ELEVENLABS_API_KEY": os.getenv("ELEVENLABS_API_KEY"),
        }

        try:
            # Check if container with this name already exists
            try:
                existing = self.client.containers.get(container_name)
                # Stop and remove existing container
                existing.stop(timeout=5)
                existing.remove()
            except NotFound:
                pass  # Container doesn't exist, good

            # Run new bot container
            container = self.client.containers.run(
                image="pipecat-bot:latest",
                name=container_name,
                detach=True,
                auto_remove=False,  # Keep container after stop for debugging
                environment=env_vars,
                network="jitsibot-network",
                restart_policy={"Name": "unless-stopped"},
                labels={
                    "jitsibot.bot_id": str(bot_id),
                    "jitsibot.room_id": str(room_id),
                    "jitsibot.persona_id": str(persona_id),
                    "jitsibot.room_name": room_name
                }
            )

            return {
                "container_id": container.short_id,
                "container_name": container_name,
                "status": "running",
                "message": f"Bot container '{container_name}' started successfully"
            }

        except DockerException as e:
            raise RuntimeError(f"Failed to spawn bot container: {e}")

    def stop_bot(self, container_id: str, timeout: int = 10) -> Dict[str, str]:
        """
        Stop and remove a bot container

        Args:
            container_id: Docker container ID
            timeout: Timeout in seconds before force kill

        Returns:
            dict: Status info

        Raises:
            NotFound: If container doesn't exist
            DockerException: If stop/remove fails
        """
        try:
            container = self.client.containers.get(container_id)
            container.stop(timeout=timeout)
            container.remove()

            return {
                "status": "stopped",
                "message": f"Bot container '{container.short_id}' stopped and removed"
            }

        except NotFound:
            # Container already removed
            return {
                "status": "stopped",
                "message": "Container not found (already removed)"
            }

        except DockerException as e:
            raise RuntimeError(f"Failed to stop bot container: {e}")

    def get_bot_logs(self, container_id: str, tail: int = 100) -> str:
        """
        Get logs from a bot container

        Args:
            container_id: Docker container ID
            tail: Number of lines to return (default 100)

        Returns:
            str: Container logs

        Raises:
            NotFound: If container doesn't exist
        """
        try:
            container = self.client.containers.get(container_id)
            logs = container.logs(tail=tail, timestamps=True)
            return logs.decode('utf-8')

        except NotFound:
            return "Container not found"

        except DockerException as e:
            return f"Error fetching logs: {e}"

    def get_bot_status(self, container_id: str) -> Dict[str, str]:
        """
        Get status of a bot container

        Args:
            container_id: Docker container ID

        Returns:
            dict: Container status info

        Raises:
            NotFound: If container doesn't exist
        """
        try:
            container = self.client.containers.get(container_id)
            container.reload()  # Refresh container info

            return {
                "container_id": container.short_id,
                "status": container.status,
                "running": container.status == "running",
                "created": container.attrs['Created'],
                "name": container.name
            }

        except NotFound:
            return {
                "container_id": container_id,
                "status": "not_found",
                "running": False
            }

    def list_all_bots(self) -> list:
        """
        List all bot containers managed by JitsiBot

        Returns:
            list: List of bot container info dicts
        """
        try:
            containers = self.client.containers.list(
                all=True,
                filters={"label": "jitsibot.bot_id"}
            )

            return [
                {
                    "container_id": c.short_id,
                    "name": c.name,
                    "status": c.status,
                    "bot_id": c.labels.get("jitsibot.bot_id"),
                    "room_id": c.labels.get("jitsibot.room_id"),
                    "persona_id": c.labels.get("jitsibot.persona_id"),
                    "room_name": c.labels.get("jitsibot.room_name")
                }
                for c in containers
            ]

        except DockerException as e:
            return []

    def cleanup_stopped_containers(self) -> int:
        """
        Remove all stopped bot containers

        Returns:
            int: Number of containers removed
        """
        removed_count = 0

        try:
            containers = self.client.containers.list(
                all=True,
                filters={
                    "label": "jitsibot.bot_id",
                    "status": "exited"
                }
            )

            for container in containers:
                container.remove()
                removed_count += 1

            return removed_count

        except DockerException:
            return removed_count
