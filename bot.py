import asyncio
import logging
import os
from datetime import datetime

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, Message, ReplyKeyboardRemove
from dotenv import load_dotenv

import database as db
import keyboards as kb
from excel_export import build_admin_excel, build_user_excel
from locales import LANG_LABELS, all_translations_for, t
from nbu_api import get_nbu_rates
from validators import validate_full_name

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = {
    int(x.strip())
    for x in os.getenv("ADMIN_ID", "").split(",")
    if x.strip().isdigit()
}

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! .env faylini tekshiring.")

CURRENCY_FLAGS = {"USD": "🇺🇸", "EUR": "🇪🇺", "RUB": "🇷🇺"}
LABEL_TO_LANG = {label: code for code, label in LANG_LABELS.items()}

dp = Dispatcher()


class RegState(StatesGroup):
    language = State()
    full_name = State()
    phone = State()


class ExchangeState(StatesGroup):
    currency = State()
    direction = State()
    amount = State()
    confirm = State()


class ProfileState(StatesGroup):
    edit_name = State()
    edit_phone = State()
    edit_lang = State()


class ReportState(StatesGroup):
    viewing = State()


def fmt(num: float) -> str:
    return f"{num:,.2f}".replace(",", " ")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


async def get_lang(message: Message, state: FSMContext) -> str:
    user = db.get_user(message.from_user.id)
    if user and user[3] in LANG_LABELS:
        return user[3]
    data = await state.get_data()
    return data.get("lang", "uz")


def format_totals_block(rows, lang: str) -> str:
    totals = db.calculate_currency_totals(rows)
    lines = [t(lang, "rep_totals_title")]
    has_any = False
    for code, flag in CURRENCY_FLAGS.items():
        item = totals[code]
        if item["total"] > 0:
            has_any = True
            lines.append(
                t(
                    lang,
                    "rep_totals_line",
                    flag=flag,
                    code=code,
                    total=fmt(item["total"]),
                    bought=fmt(item["bought"]),
                    sold=fmt(item["sold"]),
                )
            )
    if not has_any:
        lines.append(t(lang, "rep_no_data"))
    return "\n".join(lines)


async def ensure_registered(message: Message, state: FSMContext) -> bool:
    if db.get_user(message.from_user.id):
        return True
    await state.clear()
    await state.set_state(RegState.language)
    await message.answer(t("uz", "choose_lang"), reply_markup=kb.language_keyboard())
    return False


async def send_direction_prompt(message: Message, currency: str, lang: str) -> None:
    rates = await get_nbu_rates()
    flag = CURRENCY_FLAGS.get(currency, "💱")
    rate_line = (
        f"{flag} <b>1 {currency} = {fmt(rates[currency]['cb'])} UZS</b>\n"
        if rates and currency in rates
        else ""
    )
    await message.answer(
        t(lang, "ask_direction", rate_line=rate_line, currency=currency),
        parse_mode="HTML",
        reply_markup=kb.direction_keyboard(currency, lang),
    )


@dp.message(Command("id"))
async def cmd_id(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    await message.answer(t(lang, "id_msg", uid=message.from_user.id), parse_mode="HTML")


@dp.message(Command("lang"))
async def cmd_lang(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    if db.get_user(message.from_user.id):
        await state.set_state(ProfileState.edit_lang)
        await message.answer(t(lang, "choose_lang"), reply_markup=kb.language_keyboard(with_back=True))
    else:
        await state.set_state(RegState.language)
        await message.answer(t(lang, "choose_lang"), reply_markup=kb.language_keyboard())


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = db.get_user(message.from_user.id)
    if user:
        lang = user[3]
        await message.answer(
            t(lang, "welcome_back", name=user[1]),
            reply_markup=kb.main_menu_keyboard(lang),
        )
    else:
        await state.set_state(RegState.language)
        await message.answer(t("uz", "choose_lang"), reply_markup=kb.language_keyboard())


@dp.message(RegState.language, F.text.in_(set(LABEL_TO_LANG.keys())))
async def reg_language(message: Message, state: FSMContext) -> None:
    lang = LABEL_TO_LANG[message.text]
    await state.update_data(lang=lang)
    await state.set_state(RegState.full_name)
    await message.answer(t(lang, "need_reg"), reply_markup=ReplyKeyboardRemove())


@dp.message(RegState.full_name, F.text)
async def reg_full_name(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    ok, result = validate_full_name(message.text, lang)
    if not ok:
        await message.answer(result)
        return

    await state.update_data(full_name=result)
    await state.set_state(RegState.phone)
    await message.answer(t(lang, "reg_ask_phone"), reply_markup=kb.phone_keyboard(lang))


@dp.message(RegState.phone, F.contact)
async def reg_phone(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data.get("lang", "uz")
    full_name = data["full_name"]
    phone = message.contact.phone_number

    db.add_user(message.from_user.id, full_name, phone, language=lang)
    await state.clear()
    await message.answer(
        t(lang, "reg_done", name=full_name),
        reply_markup=kb.main_menu_keyboard(lang),
    )


@dp.message(RegState.phone)
async def reg_phone_invalid(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    await message.answer(t(lang, "reg_phone_invalid"), reply_markup=kb.phone_keyboard(lang))


@dp.message(StateFilter("*"), F.text.in_(all_translations_for("btn_main_menu")))
async def go_main_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)
    await message.answer(t(lang, "main_menu"), reply_markup=kb.main_menu_keyboard(lang))


@dp.message(F.text.in_(all_translations_for("btn_rates")))
async def show_rates(message: Message, state: FSMContext) -> None:
    await state.clear()
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)

    rates = await get_nbu_rates()
    if not rates:
        await message.answer(t(lang, "rates_err"), reply_markup=kb.main_menu_keyboard(lang))
        return

    source = rates["USD"].get("source", "API")
    date_str = rates["USD"].get("date", "")
    lines = [t(lang, "rates_title", source=source)]
    for code, flag in CURRENCY_FLAGS.items():
        if code in rates:
            lines.append(f"{flag} <b>1 {code}</b> = {fmt(rates[code]['cb'])} UZS")
    if date_str:
        lines.append(t(lang, "rates_date", date=date_str))

    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kb.main_menu_keyboard(lang))


@dp.message(F.text.in_(all_translations_for("btn_exchange")))
async def start_exchange(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)
    await state.set_state(ExchangeState.currency)
    await message.answer(t(lang, "ask_currency"), reply_markup=kb.currency_keyboard(lang))


@dp.message(ExchangeState.currency, F.text.in_({"USD", "EUR", "RUB"}))
async def select_currency(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    currency = message.text
    await state.update_data(currency=currency)
    await state.set_state(ExchangeState.direction)
    await send_direction_prompt(message, currency, lang)


@dp.message(ExchangeState.currency)
async def select_currency_invalid(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    await message.answer(t(lang, "currency_invalid"), reply_markup=kb.currency_keyboard(lang))


@dp.message(ExchangeState.direction, F.text.in_(all_translations_for("btn_back")))
async def back_to_currency(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    await state.set_state(ExchangeState.currency)
    await message.answer(t(lang, "ask_currency"), reply_markup=kb.currency_keyboard(lang))


@dp.message(ExchangeState.direction, F.text)
async def select_direction(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    data = await state.get_data()
    currency = data["currency"]
    valid_dirs = {f"{currency} -> UZS", f"UZS -> {currency}"}

    if message.text not in valid_dirs:
        await message.answer(t(lang, "dir_invalid"), reply_markup=kb.direction_keyboard(currency, lang))
        return

    await state.update_data(direction=message.text)
    await state.set_state(ExchangeState.amount)
    from_curr = t(lang, "uzs_label") if message.text.startswith("UZS") else currency
    await message.answer(
        t(lang, "ask_amount", from_curr=from_curr),
        reply_markup=kb.back_menu_keyboard(lang),
    )


@dp.message(ExchangeState.amount, F.text.in_(all_translations_for("btn_back")))
async def back_to_direction(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    data = await state.get_data()
    await state.set_state(ExchangeState.direction)
    await send_direction_prompt(message, data["currency"], lang)


@dp.message(ExchangeState.amount, F.text)
async def enter_amount(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    raw = message.text.replace(" ", "").replace(",", ".")
    try:
        amount = float(raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer(t(lang, "amount_invalid"))
        return

    rates = await get_nbu_rates()
    data = await state.get_data()
    currency = data["currency"]
    direction = data["direction"]

    if not rates or currency not in rates:
        await message.answer(t(lang, "rates_err"), reply_markup=kb.main_menu_keyboard(lang))
        await state.clear()
        return

    source = rates[currency].get("source", "API")
    if direction.startswith("UZS"):
        rate = rates[currency]["sell"]
        result = amount / rate
        preview = t(lang, "preview_to_curr", inp=fmt(amount), source=source, curr=currency, rate=fmt(rate), out=fmt(result))
    else:
        rate = rates[currency]["buy"]
        result = amount * rate
        preview = t(lang, "preview_to_uzs", inp=fmt(amount), source=source, curr=currency, rate=fmt(rate), out=fmt(result))

    await state.update_data(input_amount=amount, output_amount=result, rate=rate)
    await state.set_state(ExchangeState.confirm)
    await message.answer(preview, parse_mode="HTML", reply_markup=kb.confirm_keyboard(lang))


@dp.message(ExchangeState.confirm, F.text.in_(all_translations_for("btn_back")))
async def back_to_amount(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    data = await state.get_data()
    await state.set_state(ExchangeState.amount)
    from_curr = t(lang, "uzs_label") if data["direction"].startswith("UZS") else data["currency"]
    await message.answer(t(lang, "ask_amount_again", from_curr=from_curr), reply_markup=kb.back_menu_keyboard(lang))


@dp.message(ExchangeState.confirm, F.text.in_(all_translations_for("btn_confirm")))
async def confirm_exchange(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    data = await state.get_data()
    currency = data["currency"]
    direction = data["direction"]
    inp = data["input_amount"]
    out = data["output_amount"]

    db.add_exchange(message.from_user.id, currency, direction, inp, out, data["rate"])
    await state.clear()

    key = "confirm_done_to_curr" if direction.startswith("UZS") else "confirm_done_to_uzs"
    await message.answer(
        t(lang, key, inp=fmt(inp), out=fmt(out), curr=currency),
        parse_mode="HTML",
        reply_markup=kb.main_menu_keyboard(lang),
    )


@dp.message(ExchangeState.confirm)
async def confirm_invalid(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    await message.answer(t(lang, "confirm_invalid"), reply_markup=kb.confirm_keyboard(lang))


async def send_report_by_period(message: Message, state: FSMContext, period: str) -> None:
    lang = await get_lang(message, state)
    label_keys = {"today": "rep_today", "month": "rep_month", "all": "rep_all"}
    label = t(lang, label_keys[period])

    await state.set_state(ReportState.viewing)
    await state.update_data(report_period=period)

    all_rows = db.get_user_exchanges(message.from_user.id, period=period, limit=None)
    if not all_rows:
        await message.answer(t(lang, "rep_empty", label=label), parse_mode="HTML", reply_markup=kb.report_keyboard(lang))
        return

    shown_rows = all_rows[:20]
    lines = [t(lang, "rep_header", label=label, count=len(all_rows))]
    for i, (curr, direction, inp, out, rate, created_at) in enumerate(shown_rows, start=1):
        detail = f"{fmt(inp)} UZS ➔ {fmt(out)} {curr}" if direction.startswith("UZS") else f"{fmt(inp)} {curr} ➔ {fmt(out)} UZS"
        lines.append(f"{i}. <b>{detail}</b>\n   {fmt(rate)} | 🕒 {created_at}")

    if len(all_rows) > 20:
        lines.append(t(lang, "rep_more", extra=len(all_rows) - 20))

    lines.append(format_totals_block(all_rows, lang))
    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kb.report_keyboard(lang))


@dp.message(F.text.in_(all_translations_for("btn_report")))
async def open_report_menu(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await send_report_by_period(message, state, "all")


@dp.message(ReportState.viewing, F.text.in_(all_translations_for("btn_rep_today")))
async def report_today(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "today")


@dp.message(ReportState.viewing, F.text.in_(all_translations_for("btn_rep_month")))
async def report_month(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "month")


@dp.message(ReportState.viewing, F.text.in_(all_translations_for("btn_rep_all")))
async def report_all(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "all")


@dp.message(ReportState.viewing, F.text.in_(all_translations_for("btn_rep_excel")))
async def report_excel(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    data = await state.get_data()
    period = data.get("report_period", "all")
    label = t(lang, {"today": "btn_rep_today", "month": "btn_rep_month", "all": "btn_rep_all"}[period])

    rows = db.get_user_exchanges(message.from_user.id, period=period, limit=None)
    if not rows:
        await message.answer(t(lang, "excel_empty"), reply_markup=kb.report_keyboard(lang))
        return

    user = db.get_user(message.from_user.id)
    excel_bytes = build_user_excel(rows, user[1], label, lang)
    filename = f"report_{period}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"

    await message.answer_document(
        BufferedInputFile(excel_bytes, filename=filename),
        caption=t(lang, "excel_caption", label=label, count=len(rows)),
        reply_markup=kb.report_keyboard(lang),
    )


async def show_profile_card(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = db.get_user(message.from_user.id)
    lang = user[3] if user[3] in LANG_LABELS else "uz"
    await message.answer(
        t(lang, "profile_card", name=user[1], phone=user[2], lang_label=LANG_LABELS[lang], reg_at=user[4]),
        parse_mode="HTML",
        reply_markup=kb.profile_keyboard(lang),
    )


@dp.message(F.text.in_(all_translations_for("btn_profile")))
async def open_profile(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await show_profile_card(message, state)


@dp.message(F.text.in_(all_translations_for("btn_edit_name")))
async def start_edit_name(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)
    await state.set_state(ProfileState.edit_name)
    await message.answer(t(lang, "edit_name_ask"), reply_markup=kb.back_menu_keyboard(lang))


@dp.message(ProfileState.edit_name, F.text.in_(all_translations_for("btn_back")))
async def cancel_edit_name(message: Message, state: FSMContext) -> None:
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_name, F.text)
async def save_edit_name(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    ok, result = validate_full_name(message.text, lang)
    if not ok:
        await message.answer(result)
        return
    db.update_user_name(message.from_user.id, result)
    await message.answer(t(lang, "edit_name_done"))
    await show_profile_card(message, state)


@dp.message(F.text.in_(all_translations_for("btn_edit_phone")))
async def start_edit_phone(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)
    await state.set_state(ProfileState.edit_phone)
    await message.answer(t(lang, "edit_phone_ask"), reply_markup=kb.phone_keyboard(lang, with_back=True))


@dp.message(ProfileState.edit_phone, F.text.in_(all_translations_for("btn_back")))
async def cancel_edit_phone(message: Message, state: FSMContext) -> None:
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_phone, F.contact)
async def save_edit_phone_contact(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    db.update_user_phone(message.from_user.id, message.contact.phone_number)
    await message.answer(t(lang, "edit_phone_done"))
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_phone, F.text)
async def save_edit_phone_text(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    phone = message.text.strip()
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        await message.answer(t(lang, "edit_phone_invalid"))
        return
    db.update_user_phone(message.from_user.id, phone)
    await message.answer(t(lang, "edit_phone_done"))
    await show_profile_card(message, state)


@dp.message(F.text.in_(all_translations_for("btn_edit_lang")))
async def start_edit_lang(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    lang = await get_lang(message, state)
    await state.set_state(ProfileState.edit_lang)
    await message.answer(t(lang, "choose_lang"), reply_markup=kb.language_keyboard(with_back=True))


@dp.message(ProfileState.edit_lang, F.text.in_(set(LABEL_TO_LANG.keys())))
async def save_edit_lang(message: Message, state: FSMContext) -> None:
    new_lang = LABEL_TO_LANG[message.text]
    db.set_user_lang(message.from_user.id, new_lang)
    await state.clear()
    await message.answer(
        t(new_lang, "lang_saved", lang_label=LANG_LABELS[new_lang]),
        reply_markup=kb.main_menu_keyboard(new_lang),
    )


@dp.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    lang = await get_lang(message, state)
    if not is_admin(message.from_user.id):
        await message.answer(t(lang, "no_admin"))
        return

    await state.clear()
    stats = db.get_admin_stats()
    lines = [
        "🛠 <b>Admin panel</b>\n",
        f"👥 Jami foydalanuvchilar: <b>{stats['users_count']}</b> ta",
        f"🔄 Jami ayirboshlashlar: <b>{stats['total_exchanges']}</b> ta",
        f"📅 Bugungi ayirboshlashlar: <b>{stats['today_exchanges']}</b> ta",
        "\n📌 <b>Barcha foydalanuvchilar aylanmasi:</b>",
    ]
    for code, flag in CURRENCY_FLAGS.items():
        item = stats["totals"][code]
        lines.append(
            f"{flag} <b>{code}</b>: {fmt(item['total'])} "
            f"(olindi: {fmt(item['bought'])} | sotildi: {fmt(item['sold'])})"
        )

    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kb.admin_keyboard(lang))


@dp.message(F.text == kb.BTN_ADM_STATS)
async def admin_stats(message: Message, state: FSMContext) -> None:
    if is_admin(message.from_user.id):
        await cmd_admin(message, state)


@dp.message(F.text == kb.BTN_ADM_USERS)
async def admin_users(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    lang = await get_lang(message, state)
    users = db.get_all_users(limit=50)
    if not users:
        await message.answer("Hali foydalanuvchilar yo'q.", reply_markup=kb.admin_keyboard(lang))
        return

    lines = [f"👥 <b>Foydalanuvchilar ro'yxati (oxirgi {len(users)} ta):</b>\n"]
    for i, (tg_id, name, phone, u_lang, reg_at) in enumerate(users, start=1):
        lines.append(f"{i}. <b>{name}</b> | {phone} | [{u_lang}] | ID: <code>{tg_id}</code>\n   🕒 {reg_at}")

    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kb.admin_keyboard(lang))


@dp.message(F.text == kb.BTN_ADM_EXCEL)
async def admin_excel(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    lang = await get_lang(message, state)
    rows = db.get_all_exchanges_for_admin()
    if not rows:
        await message.answer("Hali ayirboshlash amallari yo'q.", reply_markup=kb.admin_keyboard(lang))
        return

    excel_bytes = build_admin_excel(rows)
    filename = f"admin_hisobot_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    await message.answer_document(
        BufferedInputFile(excel_bytes, filename=filename),
        caption=f"📥 Barcha foydalanuvchilar hisoboti — jami {len(rows)} ta amal.",
        reply_markup=kb.admin_keyboard(lang),
    )


async def start_health_server() -> None:
    app = web.Application()
    app.router.add_get("/", lambda request: web.Response(text="Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main() -> None:
    db.init_db()
    await start_health_server()
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())