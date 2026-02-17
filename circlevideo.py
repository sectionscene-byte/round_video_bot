# circlevideo.py
import os
import cv2
import asyncio
import uuid
from aiogram import Bot
from aiogram.types import Message, FSInputFile

# Папка для временных файлов
TEMP_DIR = "temp_videos"
os.makedirs(TEMP_DIR, exist_ok=True)

# Каскад для обнаружения лиц OpenCV
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

# Асинхронная обработка видео через ffmpeg
async def process_video_async(input_file: str, output_file: str, crop_filter: str):
    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-vf", crop_filter,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "copy",
        "-movflags", "+faststart",
        output_file
    ]
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{stderr.decode()}")

# Функция обработки видео
async def make_circle_video(bot: Bot, message: Message):
    unique_id = str(uuid.uuid4())
    input_file = os.path.join(TEMP_DIR, f"input_{unique_id}.mp4")
    output_file = os.path.join(TEMP_DIR, f"output_{unique_id}.mp4")

    try:
        # Скачиваем видео
        file = await bot.get_file(message.video.file_id)
        await bot.download_file(file.file_path, input_file)

        # Берем первый кадр для обнаружения лица
        cap = cv2.VideoCapture(input_file)
        ret, frame = cap.read()
        cap.release()
        if not ret or frame is None:
            await message.answer("Не удалось обработать видео.")
            return

        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2

        # Обнаружение лица
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        if len(faces) > 0:
            x, y, fw, fh = faces[0]
            cx = x + fw // 2
            cy = y + fh // 2

        # Квадратный кроп и масштабирование
        side = min(w, h)
        x1 = max(0, min(cx - side // 2, w - side))
        y1 = max(0, min(cy - side // 2, h - side))
        crop_filter = f"crop={side}:{side}:{x1}:{y1},scale=360:360"

        # Обработка видео
        await process_video_async(input_file, output_file, crop_filter)

        # Отправка как video_note
        video_note_file = FSInputFile(output_file)
        await message.answer_video_note(video_note_file)

    except Exception as e:
        await message.answer(f"Ошибка при обработке видео: {e}")

    finally:
        # Очистка временных файлов
        for f in [input_file, output_file]:
            if os.path.exists(f):
                os.remove(f)
