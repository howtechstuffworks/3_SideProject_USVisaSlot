"""
Module 1 — Telegram Listener

Connects to Telegram as the user account (read-only member) and
streams new messages from the configured target groups.

Routing:
  - Text messages  → on_text(text, meta)
  - Image messages → on_image(image_bytes, meta)

Both callbacks are injected by main.py so this module stays
decoupled from parsing and alerting logic.
"""

import logging
import os
from datetime import datetime
from typing import Callable, Awaitable

from telethon import TelegramClient, events
from telethon.tl.types import Message

import config

logger = logging.getLogger(__name__)

# Type aliases for the callback signatures
OnTextCallback = Callable[[str, dict], Awaitable[None]]
OnImageCallback = Callable[[bytes, dict], Awaitable[None]]


def build_meta(event: events.NewMessage.Event) -> dict:
    """Extract useful metadata from an event for downstream modules."""
    return {
        "message_id": event.message.id,
        "chat_id": event.chat_id,
        "chat_title": getattr(event.chat, "title", str(event.chat_id)),
        "sender_id": event.sender_id,
        "timestamp": event.message.date.isoformat() if event.message.date else datetime.utcnow().isoformat(),
    }


class TelegramListener:
    def __init__(
        self,
        on_text: OnTextCallback,
        on_image: OnImageCallback,
        session_name: str = "visa_monitor",
    ):
        self.on_text = on_text
        self.on_image = on_image
        self.client = TelegramClient(
            session_name,
            config.TG_API_ID,
            config.TG_API_HASH,
        )

    async def _handle_event(self, event: events.NewMessage.Event) -> None:
        meta = build_meta(event)
        message: Message = event.message

        if message.photo:
            logger.info("[%s] Image received from '%s'", meta["timestamp"], meta["chat_title"])
            try:
                image_bytes: bytes = await event.download_media(bytes)
                await self.on_image(image_bytes, meta)
            except Exception:
                logger.exception("Failed to download image from message %s", meta["message_id"])

        elif message.text and message.text.strip():
            logger.info("[%s] Text received from '%s': %.80s", meta["timestamp"], meta["chat_title"], message.text)
            await self.on_text(message.text, meta)

        else:
            # Sticker, gif, document, etc. — skip for now
            logger.debug("Skipping non-text/non-image message %s", meta["message_id"])

    async def start(self) -> None:
        """Connect, resolve groups, register handler, and run until disconnected."""
        await self.client.start()
        logger.info("Logged in as: %s", await self.client.get_me())

        # Resolve each configured group to a Telegram entity
        resolved_groups = []
        for group in config.TARGET_GROUPS:
            try:
                entity = await self.client.get_entity(group)
                resolved_groups.append(entity)
                logger.info("Monitoring group: %s (id=%s)", getattr(entity, "title", group), entity.id)
            except Exception:
                logger.exception("Could not resolve group '%s' — check that you are a member", group)

        if not resolved_groups:
            logger.error("No valid groups found. Exiting.")
            return

        # Register the event handler for all resolved groups
        self.client.add_event_handler(
            self._handle_event,
            events.NewMessage(chats=resolved_groups),
        )

        logger.info("Listener active. Waiting for messages...")
        await self.client.run_until_disconnected()
