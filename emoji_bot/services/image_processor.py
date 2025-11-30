import os
import tempfile
from pathlib import Path
from PIL import Image
import aiofiles
from aiogram import Bot


class ImageProcessor:
    """Process images for emoji pack creation."""

    EMOJI_SIZE = 100  # Telegram emoji size in pixels
    MIN_IMAGE_SIZE = 200  # Minimum image dimension

    def __init__(self, bot: Bot):
        self.bot = bot
        self.temp_dir = tempfile.mkdtemp(prefix="emoji_")

    async def download_image(self, file_id: str) -> Path:
        """
        Download image from Telegram.

        Args:
            file_id: Telegram file ID

        Returns:
            Path to downloaded file
        """
        file = await self.bot.get_file(file_id)
        file_path = Path(self.temp_dir) / f"original_{file_id}.png"

        await self.bot.download_file(file.file_path, file_path)

        return file_path

    def get_image_dimensions(self, image_path: Path) -> tuple[int, int]:
        """
        Get image dimensions.

        Args:
            image_path: Path to image file

        Returns:
            Tuple of (width, height)
        """
        with Image.open(image_path) as img:
            return img.size

    def validate_image(self, width: int, height: int) -> tuple[bool, str]:
        """
        Validate image dimensions.

        Returns:
            Tuple of (is_valid, error_message)
        """
        if width < self.MIN_IMAGE_SIZE or height < self.MIN_IMAGE_SIZE:
            return False, (
                f"Картинка слишком маленькая. "
                f"Отправьте изображение минимум {self.MIN_IMAGE_SIZE}×{self.MIN_IMAGE_SIZE} пикселей."
            )

        return True, ""

    def process_image(self, image_path: Path, grid_size: int) -> list[Path]:
        """
        Process image: make square, resize, and split into grid.

        Args:
            image_path: Path to original image
            grid_size: Grid size (e.g., 3 for 3x3)

        Returns:
            List of paths to emoji images (left-to-right, top-to-bottom)
        """
        with Image.open(image_path) as img:
            # Convert to RGBA for PNG support
            if img.mode != 'RGBA':
                img = img.convert('RGBA')

            # Make square by center cropping
            width, height = img.size
            min_side = min(width, height)

            left = (width - min_side) // 2
            top = (height - min_side) // 2
            right = left + min_side
            bottom = top + min_side

            img = img.crop((left, top, right, bottom))

            # Resize to grid_size * 100 pixels
            target_size = grid_size * self.EMOJI_SIZE
            img = img.resize((target_size, target_size), Image.Resampling.LANCZOS)

            # Split into grid
            emoji_paths = []

            for row in range(grid_size):
                for col in range(grid_size):
                    # Calculate crop box
                    left = col * self.EMOJI_SIZE
                    top = row * self.EMOJI_SIZE
                    right = left + self.EMOJI_SIZE
                    bottom = top + self.EMOJI_SIZE

                    # Crop and save
                    emoji_img = img.crop((left, top, right, bottom))
                    emoji_path = Path(self.temp_dir) / f"emoji_{row}_{col}.png"
                    emoji_img.save(emoji_path, "PNG")

                    emoji_paths.append(emoji_path)

            return emoji_paths

    def cleanup(self):
        """Remove all temporary files."""
        import shutil
        try:
            shutil.rmtree(self.temp_dir)
        except Exception:
            pass
