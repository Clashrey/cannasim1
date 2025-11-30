from pathlib import Path
from aiogram import Bot
from aiogram.types import InputSticker
from aiogram.types.input_file import FSInputFile
from config import OWNER_USER_ID


class EmojiPackCreator:
    """Create custom emoji packs via Telegram API."""

    # Emoji symbols to use for each sticker in the pack
    EMOJI_SYMBOLS = ["🖼️", "🎨", "✨", "🌟", "💫", "🔮", "💎", "🎯", "🎪", "🎭"]

    def __init__(self, bot: Bot):
        self.bot = bot
        self._bot_username = None

    async def get_bot_username(self) -> str:
        """Get bot username (cached)."""
        if self._bot_username is None:
            me = await self.bot.get_me()
            self._bot_username = me.username
        return self._bot_username

    async def create_pack(
        self,
        pack_name: str,
        title: str,
        emoji_paths: list[Path],
    ) -> str:
        """
        Create a new custom emoji pack.

        Args:
            pack_name: Unique pack name (will be used in URL)
            title: Display title of the pack
            emoji_paths: List of paths to emoji images (100x100 PNG)

        Returns:
            Pack name for URL (https://t.me/addemoji/{pack_name})

        Raises:
            Exception: If pack creation fails
        """
        if not emoji_paths:
            raise ValueError("No emoji images provided")

        # Create sticker objects
        stickers = []
        for i, emoji_path in enumerate(emoji_paths):
            emoji_symbol = self.EMOJI_SYMBOLS[i % len(self.EMOJI_SYMBOLS)]
            sticker = InputSticker(
                sticker=FSInputFile(emoji_path),
                emoji_list=[emoji_symbol],
                format="static",
            )
            stickers.append(sticker)

        # Create the sticker set with all stickers at once
        await self.bot.create_new_sticker_set(
            user_id=OWNER_USER_ID,
            name=pack_name,
            title=title,
            stickers=stickers,
            sticker_type="custom_emoji",
        )

        return pack_name

    async def generate_pack_name(self, title: str, user_id: int) -> str:
        """
        Generate unique pack name.

        Format: {clean_title}_{user_id}_{timestamp}_by_{bot_username}
        """
        import re
        import time

        # Clean title - only latin letters, digits, underscores
        clean_title = re.sub(r'[^a-zA-Z0-9_]', '', title)
        if not clean_title:
            clean_title = "pack"

        # Limit length
        clean_title = clean_title[:10]

        timestamp = int(time.time())
        bot_username = await self.get_bot_username()

        return f"{clean_title}_{user_id}_{timestamp}_by_{bot_username}"
