from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from services.subscription import check_subscription
from services.image_processor import ImageProcessor
from services.emoji_pack import EmojiPackCreator
from keyboards.inline import (
    get_subscription_keyboard,
    get_default_name_keyboard,
)
from states import EmojiPackStates

router = Router()

SUBSCRIBE_MESSAGE = "⚠️ Для использования бота подпишитесь на канал!"
NOT_SUBSCRIBED_MESSAGE = "Вы ещё не подписаны. Подпишитесь и нажмите кнопку снова."


@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery, state: FSMContext):
    """Handle subscription check button."""
    is_subscribed = await check_subscription(
        callback.bot,
        callback.from_user.id
    )

    if not is_subscribed:
        await callback.answer(NOT_SUBSCRIBED_MESSAGE, show_alert=True)
        return

    await callback.answer("✅ Подписка подтверждена!")

    # Clear state and show welcome
    await state.clear()
    await state.set_state(EmojiPackStates.waiting_for_image)

    await callback.message.edit_text(
        "Привет! Этот бот помогает добавлять картинки прямо внутри постов.\n\n"
        "Отправьте боту картинку — он нарежет её на пакет эмодзи. "
        "Дальше из этих эмодзи вы можете собрать картинку в любом посте, как из паззлов.\n\n"
        "Просто отправьте мне картинку!"
    )


@router.callback_query(F.data.startswith("grid_"))
async def grid_selection_callback(callback: CallbackQuery, state: FSMContext):
    """Handle grid size selection."""
    # Check subscription
    is_subscribed = await check_subscription(
        callback.bot,
        callback.from_user.id
    )

    if not is_subscribed:
        await callback.answer(NOT_SUBSCRIBED_MESSAGE, show_alert=True)
        return

    # Extract grid size
    grid_size = int(callback.data.split("_")[1])

    # Save to state
    await state.update_data(grid_size=grid_size)
    await state.set_state(EmojiPackStates.waiting_for_name)

    await callback.answer()

    # Ask for pack name
    await callback.message.edit_text(
        f"✅ Выбрана сетка: {grid_size}×{grid_size}\n\n"
        f"📝 Введите название пака (до 15 символов):\n"
        f"Или нажмите кнопку для стандартного названия — {grid_size}×{grid_size}\n\n"
        f"Совет — если вы хотите, чтобы паком пользовались другие люди, "
        f"добавьте в название размер сетки. Так люди смогут понять, "
        f"сколько эмодзи должно быть в ряду.",
        reply_markup=get_default_name_keyboard(grid_size)
    )


@router.callback_query(F.data == "default_name")
async def default_name_callback(callback: CallbackQuery, state: FSMContext):
    """Handle default name button."""
    # Check subscription
    is_subscribed = await check_subscription(
        callback.bot,
        callback.from_user.id
    )

    if not is_subscribed:
        await callback.answer(NOT_SUBSCRIBED_MESSAGE, show_alert=True)
        return

    await callback.answer()

    # Get grid size from state
    data = await state.get_data()
    grid_size = data.get("grid_size", 4)

    # Use default name
    default_name = f"{grid_size}x{grid_size}"

    await process_emoji_pack(callback.message, state, default_name, is_callback=True)


async def process_emoji_pack(
    message: Message,
    state: FSMContext,
    pack_title: str,
    is_callback: bool = False
):
    """
    Process and create the emoji pack.

    Args:
        message: Message object (for sending responses)
        state: FSM context
        pack_title: User-provided pack title
        is_callback: Whether this was triggered by a callback
    """
    # Get state data
    data = await state.get_data()
    file_id = data.get("image_file_id")
    grid_size = data.get("grid_size")

    if not file_id or not grid_size:
        await message.answer(
            "Произошла ошибка. Пожалуйста, отправьте картинку заново."
        )
        await state.clear()
        await state.set_state(EmojiPackStates.waiting_for_image)
        return

    # Send processing message
    if is_callback:
        processing_msg = await message.edit_text(
            "⏳ Создаю эмодзи-пак... Это может занять несколько секунд."
        )
    else:
        processing_msg = await message.answer(
            "⏳ Создаю эмодзи-пак... Это может занять несколько секунд."
        )

    processor = None
    try:
        # Process image
        processor = ImageProcessor(message.bot)
        image_path = await processor.download_image(file_id)
        emoji_paths = processor.process_image(image_path, grid_size)

        # Create emoji pack
        creator = EmojiPackCreator(message.bot)
        pack_name = await creator.generate_pack_name(
            pack_title,
            message.chat.id  # Use chat_id for unique pack names
        )

        await creator.create_pack(
            pack_name=pack_name,
            title=pack_title,
            emoji_paths=emoji_paths,
        )

        # Success message
        await processing_msg.edit_text(
            f"🎉 Готово! Эмодзи-пак создан!\n\n"
            f"🔗 Ссылка: https://t.me/addemoji/{pack_name}\n\n"
            f"Нажмите на ссылку, чтобы добавить эмодзи-пак и использовать его "
            f"в своих сообщениях. Просто соберите картинку в любом посте из эмодзи, "
            f"как из паззлов.\n\n"
            f"Отправьте новую картинку, чтобы создать ещё один пак!"
        )

        # Reset state
        await state.clear()
        await state.set_state(EmojiPackStates.waiting_for_image)

    except Exception as e:
        error_text = str(e)

        if "STICKER_SET_NAME_OCCUPIED" in error_text:
            error_msg = "Такое название уже занято. Попробуйте другое."
        elif "USER_NOT_PREMIUM" in error_text or "PREMIUM" in error_text.upper():
            error_msg = "Ошибка создания пака. Обратитесь к администратору."
        else:
            error_msg = (
                "Произошла ошибка. Попробуйте ещё раз или отправьте другую картинку."
            )

        await processing_msg.edit_text(f"❌ {error_msg}")

        # Reset state on error
        await state.clear()
        await state.set_state(EmojiPackStates.waiting_for_image)

    finally:
        # Cleanup
        if processor:
            processor.cleanup()
