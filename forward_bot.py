import asyncio
import os

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.environ["BOT_TOKEN"]
GROUP_CHAT_ID = int(os.environ["GROUP_CHAT_ID"])

WHATSAPP_URL = os.environ["WHATSAPP_URL"]
WHATSAPP_CHAT_ID = os.environ["WHATSAPP_CHAT_ID"]

MAX_TOKEN = os.environ["MAX_TOKEN"]
MAX_CHAT_ID = int(os.environ["MAX_CHAT_ID"])
MAX_URL = os.environ.get("MAX_URL", "https://platform-api2.max.ru/messages")

TELEGRAM_CONTACT = os.environ["TELEGRAM_CONTACT"]
MAX_CONTACT = os.environ["MAX_CONTACT"]

ALLOWED_USER_IDS = {
    int(user_id.strip())
    for user_id in os.environ["ALLOWED_USER_IDS"].split(",")
    if user_id.strip()
}

bot = Bot(token=TOKEN)
dp = Dispatcher()


def build_message(text: str, contact: str) -> str:
    return f"{text}\n\nПо всем вопросам👇👇👇\n      {contact}"


async def send_to_whatsapp(text: str) -> None:
    payload = {"chatId": WHATSAPP_CHAT_ID, "message": text}
    async with httpx.AsyncClient() as client:
        await client.post(WHATSAPP_URL, json=payload)


async def send_to_max(text: str) -> None:
    headers = {
        "Authorization": MAX_TOKEN,
        "Content-Type": "application/json",
    }
    # verify=False — у MAX сертификат Минцифры, macOS его часто не знает
    async with httpx.AsyncClient(verify=False) as client:
        await client.post(
            MAX_URL,
            params={"chat_id": MAX_CHAT_ID},
            headers=headers,
            json={"text": text},
        )


@dp.message(F.chat.type == "private")
async def forward_to_group(message: Message) -> None:
    """Получили сообщение в личке -> отправляем в тг, вацап и MAX."""
    if message.from_user is None or message.from_user.id not in ALLOWED_USER_IDS:
        await message.answer("Нет доступа.")
        return

    if message.text:
        await bot.send_message(
            GROUP_CHAT_ID,
            build_message(message.text, TELEGRAM_CONTACT),
        )
        await send_to_whatsapp(message.text)
        await send_to_max(build_message(message.text, MAX_CONTACT))
    else:
        await bot.copy_message(
            chat_id=GROUP_CHAT_ID,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
        )


async def main() -> None:
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
