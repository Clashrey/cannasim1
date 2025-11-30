from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from services.subscription import check_subscription
from services.image_processor import ImageProcessor
from keyboards.inline import get_subscription_keyboard, get_grid_keyboard
from states import EmojiPackStates
from utils.helpers import calculate_optimal_grid, validate_pack_name

router = Router()

SUBSCRIBE_MESSAGE = "⚠️ Для использования бота подпишитесь на канал!"


@router.message(F.photo)
async def handle_photo(message: Message, state: FSMContext):
    """Handle photo messages."""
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

    # Send processing message
    processing_msg = await message.answer("🖼 Получаю картинку...")

    try:
        # Get the largest photo (last in the array)
        photo = message.photo[-1]
        file_id = photo.file_id

        # Download and get dimensions
        processor = ImageProcessor(message.bot)
        image_path = await processor.download_image(file_id)
        width, height = processor.get_image_dimensions(image_path)

        # Validate image
        is_valid, error_msg = processor.validate_image(width, height)
        if not is_valid:
            await processing_msg.edit_text(error_msg)
            processor.cleanup()
            return

        # Calculate optimal grid
        optimal_grid = calculate_optimal_grid(width, height)
        min_side = min(width, height)

        # Save state
        await state.update_data(
            image_file_id=file_id,
            image_width=width,
            image_height=height,
        )
        await state.set_state(EmojiPackStates.waiting_for_grid)

        # Clean up temporary files (we'll redownload when processing)
        processor.cleanup()

        # Send grid selection message
        await processing_msg.edit_text(
            f"✅ Картинка получена!\n"
            f"📐 Размер: {width}×{height} пикселей\n\n"
            f"🎨 Выберите размер сетки для эмодзи:",
            reply_markup=get_grid_keyboard(optimal_grid, min_side)
        )

    except Exception as e:
        await processing_msg.edit_text(
            "Произошла ошибка при обработке картинки. "
            "Попробуйте ещё раз или отправьте другую картинку."
        )


@router.message(EmojiPackStates.waiting_for_name, F.text)
async def handle_pack_name(message: Message, state: FSMContext):
    """Handle pack name input."""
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

    name = message.text.strip()

    # Validate name
    is_valid, error_msg = validate_pack_name(name)
    if not is_valid:
        await message.answer(error_msg)
        return

    # Process the emoji pack
    from handlers.callbacks import process_emoji_pack
    await process_emoji_pack(message, state, name)
