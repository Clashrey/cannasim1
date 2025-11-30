from aiogram.fsm.state import State, StatesGroup


class EmojiPackStates(StatesGroup):
    """FSM states for emoji pack creation."""

    waiting_for_image = State()  # Default state - waiting for image
    waiting_for_grid = State()   # Image received, waiting for grid selection
    waiting_for_name = State()   # Grid selected, waiting for pack name
