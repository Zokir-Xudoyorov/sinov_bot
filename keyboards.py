from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

BTN_RATES = "💱 Valyuta kursi"
BTN_EXCHANGE = "🔄 Ayirboshlash"
BTN_REPORT = "📊 Hisobot"
BTN_PROFILE = "👤 Profil"
BTN_MAIN_MENU = "🏠 Bosh menyu"
BTN_BACK = "⬅️ Orqaga"
BTN_CONFIRM = "✅ Tasdiqlash"

# Hisobot filtrlari
BTN_REP_TODAY = "📅 Bugungi"
BTN_REP_MONTH = "📆 Shu oylik"
BTN_REP_ALL = "📋 Barchasi"
BTN_REP_EXCEL = "📥 Excel (.xlsx) yuklab olish"

# Profil sozlamalari
BTN_EDIT_NAME = "✏️ Ism-familiyani o'zgartirish"
BTN_EDIT_PHONE = "📱 Telefon raqamni o'zgartirish"

# Admin tugmalari
BTN_ADM_STATS = "📈 Umumiy statistika"
BTN_ADM_USERS = "👥 Foydalanuvchilar"
BTN_ADM_EXCEL = "📥 Barcha hisobotlar (Excel)"


def phone_keyboard(with_back: bool = False) -> ReplyKeyboardMarkup:
    rows = [[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]]
    if with_back:
        rows.append([KeyboardButton(text=BTN_BACK), KeyboardButton(text=BTN_MAIN_MENU)])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=not with_back)


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_RATES), KeyboardButton(text=BTN_EXCHANGE)],
            [KeyboardButton(text=BTN_REPORT), KeyboardButton(text=BTN_PROFILE)],
        ],
        resize_keyboard=True,
    )


def currency_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="USD"), KeyboardButton(text="EUR"), KeyboardButton(text="RUB")],
            [KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )


def direction_keyboard(currency: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=f"{currency} -> UZS"),
                KeyboardButton(text=f"UZS -> {currency}"),
            ],
            [KeyboardButton(text=BTN_BACK), KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )


def back_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BTN_BACK), KeyboardButton(text=BTN_MAIN_MENU)]],
        resize_keyboard=True,
    )


def confirm_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_CONFIRM)],
            [KeyboardButton(text=BTN_BACK), KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )


def report_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_REP_TODAY), KeyboardButton(text=BTN_REP_MONTH)],
            [KeyboardButton(text=BTN_REP_ALL), KeyboardButton(text=BTN_REP_EXCEL)],
            [KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )


def profile_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_EDIT_NAME)],
            [KeyboardButton(text=BTN_EDIT_PHONE)],
            [KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )


def admin_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ADM_STATS), KeyboardButton(text=BTN_ADM_USERS)],
            [KeyboardButton(text=BTN_ADM_EXCEL)],
            [KeyboardButton(text=BTN_MAIN_MENU)],
        ],
        resize_keyboard=True,
    )