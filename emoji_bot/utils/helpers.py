import re
import time


def validate_pack_name(name: str) -> tuple[bool, str]:
    """
    Validate emoji pack name.

    Returns:
        tuple: (is_valid, error_message)
    """
    if not name:
        return False, "Название не может быть пустым."

    if len(name) > 15:
        return False, "Название должно быть до 15 символов."

    # Allow letters (latin, cyrillic), digits, underscores
    pattern = r'^[\w\u0400-\u04FF]+$'
    if not re.match(pattern, name):
        return False, "Название должно содержать только буквы, цифры и подчёркивания."

    return True, ""


def generate_pack_name(
    title: str,
    user_id: int,
    bot_username: str
) -> str:
    """
    Generate unique pack name for Telegram API.

    Format: {title}_{user_id}_{timestamp}_by_{bot_username}
    """
    # Clean title for pack name (only latin letters, digits, underscores)
    clean_title = re.sub(r'[^a-zA-Z0-9_]', '', title)
    if not clean_title:
        clean_title = "pack"

    timestamp = int(time.time())

    # Bot username without @
    bot_name = bot_username.lstrip('@')

    return f"{clean_title}_{user_id}_{timestamp}_by_{bot_name}"


def calculate_optimal_grid(width: int, height: int) -> int:
    """
    Calculate optimal grid size based on image dimensions.

    Returns optimal grid size from [3, 4, 5, 6, 7].
    """
    min_side = min(width, height)

    # Each emoji is 100x100px
    optimal = min_side // 100

    # Clamp to valid range
    available = [3, 4, 5, 6, 7]

    # Find closest valid size
    closest = min(available, key=lambda x: abs(x - optimal))

    return closest
