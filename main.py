"""
Entry point — wires all modules together.

Currently only Module 1 is implemented. Callbacks for text and image
are stubs that will be replaced as Modules 2-5 are built.
"""

import asyncio
import logging
import os
import sys

# Make each module folder importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "M1_TelegramListener"))

from listener import TelegramListener

# ── Logging setup ─────────────────────────────────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/monitor.log"),
    ],
)
logger = logging.getLogger(__name__)


# ── Stub callbacks (replaced by real modules later) ───────────────────────────

async def handle_text(text: str, meta: dict) -> None:
    """Stub: Module 2 (Text Parser) will be called here."""
    logger.info("[STUB] Text message from '%s': %.120s", meta["chat_title"], text)


async def handle_image(image_bytes: bytes, meta: dict) -> None:
    """Stub: Module 3 (OCR Parser) will be called here."""
    logger.info(
        "[STUB] Image message from '%s' — %d bytes",
        meta["chat_title"],
        len(image_bytes),
    )


# ── Main ──────────────────────────────────────────────────────────────────────

async def main() -> None:
    listener = TelegramListener(
        on_text=handle_text,
        on_image=handle_image,
    )
    await listener.start()


if __name__ == "__main__":
    asyncio.run(main())
