from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from services.subscription import check_subscription
from keyboards.inline import get_subscription_keyboard
from states import EmojiPackStates

router = Router()

WELCOME_MESSAGE = """Привет! Этот бот помогает добавлять картинки прямо внутри постов.

Отправьте боту картинку — он нарежет её на пакет эмодзи. Дальше из этих эмодзи вы можете собрать картинку в любом посте, как из паззлов.

Просто отправьте мне картинку!"""

SUBSCRIBE_MESSAGE = "⚠️ Для использования бота подпишитесь на канал!"


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Handle /start command."""
    # Check subscription
    is_subscribed = await check_subscription(
        message.bot,
        message.from_user.id
    )

    if not is_subscribed:
        await message.answer(
            SUBSCRIBE_MESSAGE,
            reply_markup=get_subscription_keyboard()
        )
        return

    # Clear any existing state
    await state.clear()
    await state.set_state(EmojiPackStates.waiting_for_image)

    await message.answer(WELCOME_MESSAGE)
