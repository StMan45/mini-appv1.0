from __future__ import annotations

import asyncio
import logging
from collections import defaultdict

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
import httpx

from ai_client import AIClient
from config import Settings
from link_utils import fetch_link_description, is_valid_url, split_link_command_args
from models import SavedLink
from prompts import COMMAND_PROMPTS, HELP_TEXT
from services.storage import StorageService


TELEGRAM_MESSAGE_LIMIT = 4096


def split_message(text: str, limit: int = TELEGRAM_MESSAGE_LIMIT) -> list[str]:
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    current = text
    while len(current) > limit:
        split_at = current.rfind("\n", 0, limit)
        if split_at == -1:
            split_at = limit
        chunks.append(current[:split_at].strip())
        current = current[split_at:].strip()
    if current:
        chunks.append(current)
    return chunks


async def send_long_message(message: Message, text: str) -> None:
    for chunk in split_message(text):
        await message.answer(chunk)


def format_saved_links(links: list[SavedLink]) -> str:
    if not links:
        return (
            "У тебя пока нет сохраненных ссылок.\n\n"
            "Сохрани первую так:\n"
            "/save https://example.com краткое описание сайта"
        )

    lines = ["Твои сохраненные ссылки:"]
    for link in links:
        lines.append(f"\n{link.id}. {link.url}\n{link.description}")
    return "\n".join(lines)


def mini_app_keyboard(settings: Settings) -> InlineKeyboardMarkup | None:
    if not settings.mini_app_url:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Open Mini App",
                    web_app=WebAppInfo(url=settings.mini_app_url),
                )
            ]
        ]
    )


def build_dispatcher(
    bot: Bot,
    settings: Settings,
    ai_client: AIClient,
    storage: StorageService,
) -> Dispatcher:
    dispatcher = Dispatcher()
    user_history: defaultdict[int, list[dict[str, str]]] = defaultdict(list)

    async def ask_ai(
        message: Message,
        user_text: str,
        extra_instruction: str | None = None,
    ) -> None:
        if not message.from_user:
            return

        user_id = message.from_user.id
        await message.bot.send_chat_action(message.chat.id, "typing")

        try:
            answer = await ai_client.ask(
                user_message=user_text,
                history=user_history[user_id],
                extra_instruction=extra_instruction,
            )
        except httpx.HTTPError as error:
            logging.exception("AI API request failed")
            await message.answer(
                "Не получилось получить ответ от AI API. "
                f"Проверь OPENROUTER_API_KEY, AI_MODEL и доступность сервиса.\n\nОшибка: {error}"
            )
            return
        except Exception as error:
            logging.exception("Unexpected bot error")
            await message.answer(f"Произошла ошибка: {error}")
            return

        user_history[user_id].append({"role": "user", "content": user_text})
        user_history[user_id].append({"role": "assistant", "content": answer})
        user_history[user_id] = user_history[user_id][-settings.max_history_messages :]

        await send_long_message(message, answer)

    @dispatcher.startup()
    async def on_startup() -> None:
        await bot.set_my_commands(
            [
                BotCommand(command="start", description="🚀 Запустить SMM-помощника"),
                BotCommand(command="help", description="🧭 Показать подсказку по возможностям"),
                BotCommand(command="preset", description="🎨 Подобрать стиль для Stories/видео"),
                BotCommand(command="fonts", description="🔤 Подобрать font pairs под визуал"),
                BotCommand(command="reels", description="🎬 Собрать идею и монтаж Reels"),
                BotCommand(command="idea", description="💡 Придумать идеи контента"),
                BotCommand(command="save", description="🔖 Сохранить полезную ссылку"),
                BotCommand(command="links", description="📚 Показать мои сохраненные ссылки"),
                BotCommand(command="linkdelete", description="🗑️ Удалить ссылку по ID"),
                BotCommand(command="reset", description="🧹 Очистить историю диалога"),
            ]
        )

    @dispatcher.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(
            "Привет! Я AI-помощник для начинающего SMM-специалиста.\n\n"
            f"{HELP_TEXT}",
            reply_markup=mini_app_keyboard(settings),
        )

    @dispatcher.message(Command("help"))
    async def help_command(message: Message) -> None:
        await message.answer(HELP_TEXT, reply_markup=mini_app_keyboard(settings))

    @dispatcher.message(Command("reset"))
    async def reset_command(message: Message) -> None:
        if message.from_user:
            user_history.pop(message.from_user.id, None)
        await message.answer("История диалога очищена. Можно начать новый запрос.")

    @dispatcher.message(Command("save"))
    async def save_link_command(message: Message, command: CommandObject) -> None:
        if not message.from_user:
            return

        url, description = split_link_command_args(command.args)
        if not url or not is_valid_url(url):
            await message.answer(
                "Пришли ссылку в формате:\n"
                "/save https://example.com краткое описание сайта\n\n"
                "Описание можно не писать, тогда я попробую получить его со страницы."
            )
            return

        await message.bot.send_chat_action(message.chat.id, "typing")
        if not description:
            description = await fetch_link_description(url)

        saved_link = storage.save_link(
            telegram_user_id=message.from_user.id,
            url=url,
            description=description[:600],
        )
        await message.answer(
            "Ссылка сохранена.\n\n"
            f"ID: {saved_link.id}\n"
            f"URL: {saved_link.url}\n"
            f"Описание: {saved_link.description}"
        )

    @dispatcher.message(Command("links"))
    async def list_links_command(message: Message) -> None:
        if not message.from_user:
            return

        links = storage.list_links(message.from_user.id)
        await send_long_message(message, format_saved_links(links))

    @dispatcher.message(Command("linkdelete"))
    async def delete_link_command(message: Message, command: CommandObject) -> None:
        if not message.from_user:
            return

        raw_id = (command.args or "").strip()
        if not raw_id.isdigit():
            await message.answer("Укажи ID ссылки для удаления, например: /linkdelete 3")
            return

        deleted = storage.delete_link(message.from_user.id, int(raw_id))
        if deleted:
            await message.answer(f"Ссылка с ID {raw_id} удалена.")
        else:
            await message.answer(f"Ссылка с ID {raw_id} не найдена.")

    @dispatcher.message(Command("preset", "fonts", "reels", "idea"))
    async def specialized_command(message: Message, command: CommandObject) -> None:
        command_name = command.command or ""
        user_text = command.args or "Пользователь не указал детали. Задай уточняющие вопросы."
        await ask_ai(
            message=message,
            user_text=user_text,
            extra_instruction=COMMAND_PROMPTS.get(command_name),
        )

    @dispatcher.message(F.text)
    async def text_message(message: Message) -> None:
        await ask_ai(message=message, user_text=message.text or "")

    @dispatcher.message()
    async def unsupported_message(message: Message) -> None:
        await message.answer(
            "Пока я лучше всего работаю с текстовыми запросами. "
            "Опиши нишу, стиль, задачу для Stories/Reels или желаемые шрифты текстом."
        )

    return dispatcher


async def run_bot_polling(settings: Settings, storage: StorageService) -> None:
    bot = Bot(token=settings.telegram_bot_token)
    ai_client = AIClient(settings)
    dispatcher = build_dispatcher(bot, settings, ai_client, storage)

    try:
        await dispatcher.start_polling(bot)
    finally:
        await ai_client.close()
        await bot.session.close()


def run_bot(settings: Settings, storage: StorageService) -> None:
    asyncio.run(run_bot_polling(settings, storage))
