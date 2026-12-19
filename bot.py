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
from nbu_api import get_nbu_rates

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

dp = Dispatcher()


class RegState(StatesGroup):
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


class ReportState(StatesGroup):
    viewing = State()


def fmt(num: float) -> str:
    return f"{num:,.2f}".replace(",", " ")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def format_totals_block(rows) -> str:
    totals = db.calculate_currency_totals(rows)
    lines = ["\n📌 <b>Umumiy statistika:</b>"]
    has_any = False
    for code, flag in CURRENCY_FLAGS.items():
        t = totals[code]
        if t["total"] > 0:
            has_any = True
            lines.append(
                f"{flag} <b>{code}</b>: jami {fmt(t['total'])} "
                f"(olindi: {fmt(t['bought'])} | sotildi: {fmt(t['sold'])})"
            )
    if not has_any:
        lines.append("Ma'lumot yo'q.")
    return "\n".join(lines)


async def ensure_registered(message: Message, state: FSMContext) -> bool:
    if db.get_user(message.from_user.id):
        return True
    await state.clear()
    await state.set_state(RegState.full_name)
    await message.answer(
        "Botdan foydalanish uchun avval ro'yxatdan o'ting.\n\n"
        "Ism va familiyangizni kiriting:",
        reply_markup=ReplyKeyboardRemove(),
    )
    return False


async def send_direction_prompt(message: Message, currency: str) -> None:
    rates = await get_nbu_rates()
    flag = CURRENCY_FLAGS.get(currency, "💱")

    if rates and currency in rates:
        rate_text = f"{flag} <b>1 {currency} = {fmt(rates[currency]['cb'])} so'm</b>\n"
    else:
        rate_text = ""

    await message.answer(
        f"{rate_text}{currency} uchun ayirboshlash yo'nalishini tanlang:",
        parse_mode="HTML",
        reply_markup=kb.direction_keyboard(currency),
    )


# --- /id buyrug'i (ADMIN_ID ni bilish uchun) ---
@dp.message(Command("id"))
async def cmd_id(message: Message) -> None:
    await message.answer(
        f"Sizning Telegram ID raqamingiz: <code>{message.from_user.id}</code>\n"
        "Admin panel uchun buni .env faylida <code>ADMIN_ID=...</code> qilib saqlang.",
        parse_mode="HTML",
    )


# --- /start va ro'yxatdan o'tish ---
@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = db.get_user(message.from_user.id)
    if user:
        await message.answer(
            f"Xush kelibsiz, {user[1]}!\nKerakli bo'limni tanlang:",
            reply_markup=kb.main_menu_keyboard(),
        )
    else:
        await state.set_state(RegState.full_name)
        await message.answer(
            "Assalomu alaykum! Botdan foydalanish uchun ro'yxatdan o'ting.\n\n"
            "Ism va familiyangizni kiriting:",
            reply_markup=ReplyKeyboardRemove(),
        )


@dp.message(RegState.full_name, F.text)
async def reg_full_name(message: Message, state: FSMContext) -> None:
    full_name = message.text.strip()
    if len(full_name) < 3:
        await message.answer("Iltimos, ism va familiyangizni to'liqroq kiriting:")
        return

    await state.update_data(full_name=full_name)
    await state.set_state(RegState.phone)
    await message.answer(
        "Endi pastdagi tugma orqali telefon raqamingizni yuboring:",
        reply_markup=kb.phone_keyboard(),
    )


@dp.message(RegState.phone, F.contact)
async def reg_phone(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    full_name = data["full_name"]
    phone = message.contact.phone_number

    db.add_user(message.from_user.id, full_name, phone)
    await state.clear()
    await message.answer(
        f"Ro'yxatdan muvaffaqiyatli o'tdingiz, {full_name}!\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=kb.main_menu_keyboard(),
    )


@dp.message(RegState.phone)
async def reg_phone_invalid(message: Message) -> None:
    await message.answer(
        "Iltimos, pastdagi '📱 Telefon raqamni yuborish' tugmasini bosing.",
        reply_markup=kb.phone_keyboard(),
    )


# --- Istalgan holatdan Bosh menyuga qaytish ---
@dp.message(StateFilter("*"), F.text == kb.BTN_MAIN_MENU)
async def go_main_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    if not await ensure_registered(message, state):
        return
    await message.answer("Bosh menyu:", reply_markup=kb.main_menu_keyboard())


# --- 1. Valyuta kursi ---
@dp.message(F.text == kb.BTN_RATES)
async def show_rates(message: Message, state: FSMContext) -> None:
    await state.clear()
    if not await ensure_registered(message, state):
        return

    rates = await get_nbu_rates()
    if not rates:
        await message.answer(
            "Valyuta kurslarini olib bo'lmadi. Birozdan so'ng qayta urinib ko'ring.",
            reply_markup=kb.main_menu_keyboard(),
        )
        return

    source = rates["USD"].get("source", "API")
    date_str = rates["USD"].get("date", "")
    lines = [f"💱 <b>Real vaqtdagi valyuta kurslari</b>\n🏦 Manba: {source}\n"]

    for code, flag in CURRENCY_FLAGS.items():
        if code in rates:
            r = rates[code]
            lines.append(f"{flag} <b>1 {code}</b> = {fmt(r['cb'])} so'm")

    if date_str:
        lines.append(f"\n🕒 Sana: {date_str}")

    await message.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=kb.main_menu_keyboard(),
    )


# --- 2. Ayirboshlash ---
@dp.message(F.text == kb.BTN_EXCHANGE)
async def start_exchange(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await state.set_state(ExchangeState.currency)
    await message.answer(
        "Qaysi valyutani ayirboshlamoqchisiz?",
        reply_markup=kb.currency_keyboard(),
    )


@dp.message(ExchangeState.currency, F.text.in_({"USD", "EUR", "RUB"}))
async def select_currency(message: Message, state: FSMContext) -> None:
    currency = message.text
    await state.update_data(currency=currency)
    await state.set_state(ExchangeState.direction)
    await send_direction_prompt(message, currency)


@dp.message(ExchangeState.currency)
async def select_currency_invalid(message: Message) -> None:
    await message.answer(
        "Iltimos, tugmalardan birini tanlang (USD, EUR yoki RUB):",
        reply_markup=kb.currency_keyboard(),
    )


@dp.message(ExchangeState.direction, F.text == kb.BTN_BACK)
async def back_to_currency(message: Message, state: FSMContext) -> None:
    await state.set_state(ExchangeState.currency)
    await message.answer(
        "Qaysi valyutani ayirboshlamoqchisiz?",
        reply_markup=kb.currency_keyboard(),
    )


@dp.message(ExchangeState.direction, F.text)
async def select_direction(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    currency = data["currency"]
    valid_dirs = {f"{currency} -> UZS", f"UZS -> {currency}"}

    if message.text not in valid_dirs:
        await message.answer(
            "Iltimos, tugmalardan birini tanlang:",
            reply_markup=kb.direction_keyboard(currency),
        )
        return

    await state.update_data(direction=message.text)
    await state.set_state(ExchangeState.amount)

    from_curr = "so'm (UZS)" if message.text.startswith("UZS") else currency
    await message.answer(
        f"Ayirboshlamoqchi bo'lgan summani kiriting ({from_curr}):",
        reply_markup=kb.back_menu_keyboard(),
    )


@dp.message(ExchangeState.amount, F.text == kb.BTN_BACK)
async def back_to_direction(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    currency = data["currency"]
    await state.set_state(ExchangeState.direction)
    await send_direction_prompt(message, currency)


@dp.message(ExchangeState.amount, F.text)
async def enter_amount(message: Message, state: FSMContext) -> None:
    raw = message.text.replace(" ", "").replace(",", ".")
    try:
        amount = float(raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Iltimos, 0 dan katta to'g'ri raqam kiriting (masalan: 1000000):")
        return

    rates = await get_nbu_rates()
    data = await state.get_data()
    currency = data["currency"]
    direction = data["direction"]

    if not rates or currency not in rates:
        await message.answer(
            "Valyuta kursini olib bo'lmadi. Birozdan so'ng qayta urinib ko'ring.",
            reply_markup=kb.main_menu_keyboard(),
        )
        await state.clear()
        return

    source = rates[currency].get("source", "API")

    if direction.startswith("UZS"):
        rate = rates[currency]["sell"]
        result = amount / rate
        preview = (
            f"📥 Kiritilgan summa: <b>{fmt(amount)} so'm</b>\n"
            f"📈 Kurs ({source}): 1 {currency} = {fmt(rate)} so'm\n"
            f"📤 Natija: <b>{fmt(result)} {currency}</b>\n\n"
            "Ayirboshlashni tasdiqlaysizmi?"
        )
    else:
        rate = rates[currency]["buy"]
        result = amount * rate
        preview = (
            f"📥 Kiritilgan summa: <b>{fmt(amount)} {currency}</b>\n"
            f"📉 Kurs ({source}): 1 {currency} = {fmt(rate)} so'm\n"
            f"📤 Natija: <b>{fmt(result)} so'm</b>\n\n"
            "Ayirboshlashni tasdiqlaysizmi?"
        )

    await state.update_data(input_amount=amount, output_amount=result, rate=rate)
    await state.set_state(ExchangeState.confirm)
    await message.answer(preview, parse_mode="HTML", reply_markup=kb.confirm_keyboard())


@dp.message(ExchangeState.confirm, F.text == kb.BTN_BACK)
async def back_to_amount(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    currency = data["currency"]
    direction = data["direction"]
    await state.set_state(ExchangeState.amount)
    from_curr = "so'm (UZS)" if direction.startswith("UZS") else currency
    await message.answer(
        f"Summani qaytadan kiriting ({from_curr}):",
        reply_markup=kb.back_menu_keyboard(),
    )


@dp.message(ExchangeState.confirm, F.text == kb.BTN_CONFIRM)
async def confirm_exchange(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    currency = data["currency"]
    direction = data["direction"]
    inp = data["input_amount"]
    out = data["output_amount"]
    rate = data["rate"]

    db.add_exchange(
        telegram_id=message.from_user.id,
        currency=currency,
        direction=direction,
        input_amount=inp,
        output_amount=out,
        rate=rate,
    )
    await state.clear()

    if direction.startswith("UZS"):
        text = f"✅ Siz <b>{fmt(inp)} so'm</b>ni <b>{fmt(out)} {currency}</b> ga ayirboshladingiz!"
    else:
        text = f"✅ Siz <b>{fmt(inp)} {currency}</b>ni <b>{fmt(out)} so'm</b> ga ayirboshladingiz!"

    await message.answer(text, parse_mode="HTML", reply_markup=kb.main_menu_keyboard())


@dp.message(ExchangeState.confirm)
async def confirm_invalid(message: Message) -> None:
    await message.answer(
        "Iltimos, '✅ Tasdiqlash', '⬅️ Orqaga' yoki '🏠 Bosh menyu' tugmasini bosing.",
        reply_markup=kb.confirm_keyboard(),
    )


# --- 3. Hisobot (filtr, statistika va Excel eksport) ---
async def send_report_by_period(message: Message, state: FSMContext, period: str) -> None:
    labels = {
        "today": "Bugungi hisobot",
        "month": "Shu oylik hisobot",
        "all": "Barcha hisobotlar",
    }
    label = labels[period]
    await state.set_state(ReportState.viewing)
    await state.update_data(report_period=period)

    all_rows = db.get_user_exchanges(message.from_user.id, period=period, limit=None)
    if not all_rows:
        await message.answer(
            f"📊 <b>{label}</b>\n\nBu davr uchun ayirboshlash amallari topilmadi.",
            parse_mode="HTML",
            reply_markup=kb.report_keyboard(),
        )
        return

    shown_rows = all_rows[:20]
    lines = [f"📊 <b>{label}</b> (jami: {len(all_rows)} ta):\n"]
    for i, (curr, direction, inp, out, rate, created_at) in enumerate(shown_rows, start=1):
        if direction.startswith("UZS"):
            detail = f"{fmt(inp)} so'm ➔ {fmt(out)} {curr}"
        else:
            detail = f"{fmt(inp)} {curr} ➔ {fmt(out)} so'm"
        lines.append(f"{i}. <b>{detail}</b>\n   Kurs: {fmt(rate)} | 🕒 {created_at}")

    if len(all_rows) > 20:
        lines.append(f"\n<i>...yana {len(all_rows) - 20} ta amal Excel faylida to'liq ko'rinadi.</i>")

    lines.append(format_totals_block(all_rows))

    await message.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=kb.report_keyboard(),
    )


@dp.message(F.text == kb.BTN_REPORT)
async def open_report_menu(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await send_report_by_period(message, state, "all")


@dp.message(ReportState.viewing, F.text == kb.BTN_REP_TODAY)
async def report_today(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "today")


@dp.message(ReportState.viewing, F.text == kb.BTN_REP_MONTH)
async def report_month(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "month")


@dp.message(ReportState.viewing, F.text == kb.BTN_REP_ALL)
async def report_all(message: Message, state: FSMContext) -> None:
    await send_report_by_period(message, state, "all")


@dp.message(ReportState.viewing, F.text == kb.BTN_REP_EXCEL)
async def report_excel(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    period = data.get("report_period", "all")
    labels = {"today": "Bugungi", "month": "Shu oylik", "all": "Barchasi"}

    rows = db.get_user_exchanges(message.from_user.id, period=period, limit=None)
    if not rows:
        await message.answer(
            "Eksport qilish uchun ushbu davrda ma'lumot mavjud emas.",
            reply_markup=kb.report_keyboard(),
        )
        return

    user = db.get_user(message.from_user.id)
    excel_bytes = build_user_excel(rows, user[1], labels[period])
    filename = f"hisobot_{period}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"

    await message.answer_document(
        BufferedInputFile(excel_bytes, filename=filename),
        caption=f"📥 Hisobot ({labels[period]}) — jami {len(rows)} ta amal.",
        reply_markup=kb.report_keyboard(),
    )


# --- 4. Profil / Sozlamalar ---
async def show_profile_card(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = db.get_user(message.from_user.id)
    await message.answer(
        f"👤 <b>Profilingiz</b>\n\n"
        f"• Ism-familiya: <b>{user[1]}</b>\n"
        f"• Telefon: <b>{user[2]}</b>\n"
        f"• Ro'yxatdan o'tgan sana: {user[3]}",
        parse_mode="HTML",
        reply_markup=kb.profile_keyboard(),
    )


@dp.message(F.text == kb.BTN_PROFILE)
async def open_profile(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await show_profile_card(message, state)


@dp.message(F.text == kb.BTN_EDIT_NAME)
async def start_edit_name(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await state.set_state(ProfileState.edit_name)
    await message.answer(
        "Yangi ism va familiyangizni kiriting:",
        reply_markup=kb.back_menu_keyboard(),
    )


@dp.message(ProfileState.edit_name, F.text == kb.BTN_BACK)
async def cancel_edit_name(message: Message, state: FSMContext) -> None:
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_name, F.text)
async def save_edit_name(message: Message, state: FSMContext) -> None:
    new_name = message.text.strip()
    if len(new_name) < 3:
        await message.answer("Iltimos, ism va familiyani to'liqroq kiriting:")
        return

    db.update_user_name(message.from_user.id, new_name)
    await message.answer("✅ Ism-familiyangiz muvaffaqiyatli yangilandi!")
    await show_profile_card(message, state)


@dp.message(F.text == kb.BTN_EDIT_PHONE)
async def start_edit_phone(message: Message, state: FSMContext) -> None:
    if not await ensure_registered(message, state):
        return
    await state.set_state(ProfileState.edit_phone)
    await message.answer(
        "Yangi telefon raqamingizni tugma orqali yuboring (yoki +998... ko'rinishida yozing):",
        reply_markup=kb.phone_keyboard(with_back=True),
    )


@dp.message(ProfileState.edit_phone, F.text == kb.BTN_BACK)
async def cancel_edit_phone(message: Message, state: FSMContext) -> None:
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_phone, F.contact)
async def save_edit_phone_contact(message: Message, state: FSMContext) -> None:
    db.update_user_phone(message.from_user.id, message.contact.phone_number)
    await message.answer("✅ Telefon raqamingiz yangilandi!")
    await show_profile_card(message, state)


@dp.message(ProfileState.edit_phone, F.text)
async def save_edit_phone_text(message: Message, state: FSMContext) -> None:
    phone = message.text.strip()
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        await message.answer("Noto'g'ri raqam! Masalan +998901234567 deb yozing yoki tugmani bosing:")
        return

    db.update_user_phone(message.from_user.id, phone)
    await message.answer("✅ Telefon raqamingiz yangilandi!")
    await show_profile_card(message, state)


# --- 5. Admin panel (/admin) ---
@dp.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Sizda admin huquqi yo'q.")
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
        t = stats["totals"][code]
        lines.append(
            f"{flag} <b>{code}</b>: {fmt(t['total'])} "
            f"(olindi: {fmt(t['bought'])} | sotildi: {fmt(t['sold'])})"
        )

    await message.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=kb.admin_keyboard(),
    )


@dp.message(F.text == kb.BTN_ADM_STATS)
async def admin_stats(message: Message, state: FSMContext) -> None:
    if is_admin(message.from_user.id):
        await cmd_admin(message, state)


@dp.message(F.text == kb.BTN_ADM_USERS)
async def admin_users(message: Message) -> None:
    if not is_admin(message.from_user.id):
        return

    users = db.get_all_users(limit=50)
    if not users:
        await message.answer("Hali foydalanuvchilar yo'q.", reply_markup=kb.admin_keyboard())
        return

    lines = [f"👥 <b>Foydalanuvchilar ro'yxati (oxirgi {len(users)} ta):</b>\n"]
    for i, (tg_id, name, phone, reg_at) in enumerate(users, start=1):
        lines.append(f"{i}. <b>{name}</b> | {phone} | ID: <code>{tg_id}</code>\n   🕒 {reg_at}")

    await message.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=kb.admin_keyboard(),
    )


@dp.message(F.text == kb.BTN_ADM_EXCEL)
async def admin_excel(message: Message) -> None:
    if not is_admin(message.from_user.id):
        return

    rows = db.get_all_exchanges_for_admin()
    if not rows:
        await message.answer("Hali ayirboshlash amallari yo'q.", reply_markup=kb.admin_keyboard())
        return

    excel_bytes = build_admin_excel(rows)
    filename = f"admin_hisobot_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"

    await message.answer_document(
        BufferedInputFile(excel_bytes, filename=filename),
        caption=f"📥 Barcha foydalanuvchilar hisoboti — jami {len(rows)} ta amal.",
        reply_markup=kb.admin_keyboard(),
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