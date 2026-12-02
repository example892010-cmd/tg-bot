"""Application entry point for FileStore-Yato.

Create and register an asyncio event loop BEFORE importing Pyrogram (through
bot.py). Pyrogram/Pyrofork may call asyncio.get_event_loop() during import,
which raises RuntimeError on newer Python versions if no loop is registered.
"""

import asyncio
import logging
import sys


def create_and_set_event_loop():
    """Create an event loop and register it for the current thread."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError("The current event loop is closed")
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop


# IMPORTANT: this must happen before importing bot / pyrogram.
loop = create_and_set_event_loop()

# Imports that may indirectly import Pyrogram must stay below loop setup.
from bot import Bot, web_app  # noqa: E402
from pyrogram import compose  # noqa: E402
from config import (  # noqa: E402
    SESSION,
    WORKERS,
    DB_CHANNEL,
    FSUBS,
    TOKEN,
    ADMINS,
    MESSAGES,
    AUTO_DEL,
    DB_URI,
    DB_NAME,
    API_ID,
    API_HASH,
    PROTECT,
    DISABLE_BTN,
)


async def main():
    """Start the Telegram bot using the existing project configuration."""
    app = [
        Bot(
            SESSION,
            WORKERS,
            DB_CHANNEL,
            FSUBS,
            TOKEN,
            ADMINS,
            MESSAGES,
            AUTO_DEL,
            DB_URI,
            DB_NAME,
            API_ID,
            API_HASH,
            PROTECT,
            DISABLE_BTN,
        )
    ]
    await compose(app)


async def runner():
    """Run the Telegram bot and the existing web server concurrently."""
    await asyncio.gather(main(), web_app())


def run():
    """Run the application on the event loop registered before imports."""
    try:
        loop.run_until_complete(runner())
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if not loop.is_closed():
                loop.run_until_complete(loop.shutdown_asyncgens())
        except Exception:
            logging.exception("Error while shutting down asynchronous generators")
        finally:
            if not loop.is_closed():
                loop.close()
            asyncio.set_event_loop(None)


if __name__ == "__main__":
    run()
