from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from config import REQUIRED_CHANNEL


async def check_subscription(bot: Bot, user_id: int) -> bool:
    """
    Check if user is subscribed to the required channel.

    Args:
        bot: Bot instance
        user_id: Telegram user ID

    Returns:
        True if user is subscribed, False otherwise
    """
    try:
        member = await bot.get_chat_member(
            chat_id=f"@{REQUIRED_CHANNEL}",
            user_id=user_id
        )

        # User is subscribed if they are member, admin, or creator
        allowed_statuses = [
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        ]

        return member.status in allowed_statuses

    except Exception:
        # If we can't check, assume not subscribed
        # This can happen if bot is not admin in channel
        return False
