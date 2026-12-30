from aiogram import Router, types
from aiogram.filters import Command, CommandStart
from asgiref.sync import sync_to_async
from django.conf import settings

from users import services

router = Router()

_link_and_issue = sync_to_async(services.link_telegram_and_issue_code)
_reset_code = sync_to_async(services.issue_reset_code_for_telegram)

TTL = settings.VERIFICATION_CODE_TTL_MINUTES


@router.message(CommandStart())
async def start_handler(message: types.Message):
    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Откройте Telegram через ссылку из регистрации.")
        return

    status, code = await _link_and_issue(args[1], message.from_user.id)

    if status == services.TELEGRAM_OK:
        await message.answer(
            "Telegram успешно подключён ✅\n\n"
            f"Ваш код подтверждения:\n<b>{code}</b>\n\n"
            f"Код действителен {TTL} минут.",
            parse_mode="HTML",
        )
    elif status == services.TELEGRAM_ALREADY_VERIFIED:
        await message.answer("Этот аккаунт уже подтверждён. Можно входить ✅")
    elif status == services.TELEGRAM_TAKEN:
        await message.answer("Этот Telegram уже привязан к другому аккаунту.")
    else:
        await message.answer("Ссылка недействительна.")


@router.message(Command("reset"))
async def reset_handler(message: types.Message):
    code = await _reset_code(message.from_user.id)
    if not code:
        await message.answer("К этому Telegram не привязан активный аккаунт.")
        return
    await message.answer(
        f"Код для сброса пароля:\n<b>{code}</b>\n\nДействителен {TTL} минут.\n"
        "Никому его не сообщайте.",
        parse_mode="HTML",
    )
