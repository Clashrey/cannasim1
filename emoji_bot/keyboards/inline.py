from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import REQUIRED_CHANNEL


def get_subscription_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for subscription check."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Подписаться на канал",
                    url=f"https://t.me/{REQUIRED_CHANNEL}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Я подписался",
                    callback_data="check_subscription",
                )
            ],
        ]
    )


def get_grid_keyboard(
    optimal_size: int, min_side: int
) -> InlineKeyboardMarkup:
    """Keyboard for grid size selection."""
    available_sizes = [3, 4, 5, 6, 7]

    # Filter sizes based on image dimensions
    # Each emoji is 100x100px, so minimum image side should be at least size * 100
    valid_sizes = [s for s in available_sizes if min_side >= s * 100]

    # If image is too small, at least offer 3x3
    if not valid_sizes:
        valid_sizes = [3]

    # Limit to reasonable range around optimal
    if len(valid_sizes) > 5:
        # Find optimal index and take surrounding values
        opt_idx = valid_sizes.index(optimal_size) if optimal_size in valid_sizes else len(valid_sizes) // 2
        start = max(0, opt_idx - 2)
        end = min(len(valid_sizes), start + 5)
        valid_sizes = valid_sizes[start:end]

    buttons = []
    for size in valid_sizes:
        emoji_count = size * size
        text = f"{size}×{size} ({emoji_count} эмодзи)"
        if size == optimal_size:
            text += " ⭐"
        buttons.append([
            InlineKeyboardButton(
                text=text,
                callback_data=f"grid_{size}",
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_default_name_keyboard(grid_size: int) -> InlineKeyboardMarkup:
    """Keyboard with default name option."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"📋 Стандартное название ({grid_size}x{grid_size})",
                    callback_data="default_name",
                )
            ]
        ]
    )
