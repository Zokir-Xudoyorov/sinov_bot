from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from locales import LANG_LABELS, t

BTN_ADM_STATS = "📈 Umumiy statistika"
BTN_ADM_USERS = "👥 Foydalanuvchilar"
BTN_ADM_EXCEL = "📥 Barcha hisobotlar (Excel)"


def language_keyboard(with_back: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=LANG_LABELS["uz"])],
        [KeyboardButton(text=LANG_LABELS["ru"]), KeyboardButton(text=LANG_LABELS["en"])],
    ]
    if with_back:
        rows.append([KeyboardButton(text=t("uz", "btn_main_menu"))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def phone_keyboard(lang: str = "uz", with_back: bool = False) -> ReplyKeyboardMarkup:
    rows = [[KeyboardButton(text=t(lang, "btn_phone"), request_contact=True)]]
    if with_back:
        rows.append([
            KeyboardButton(text=t(lang, "btn_back")),
            KeyboardButton(text=t(lang, "btn_main_menu")),
        ])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=not with_back)


def main_menu_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_rates")), KeyboardButton(text=t(lang, "btn_exchange"))],
            [KeyboardButton(text=t(lang, "btn_report")), KeyboardButton(text=t(lang, "btn_profile"))],
        ],
        resize_keyboard=True,
    )


def currency_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="USD"), KeyboardButton(text="EUR"), KeyboardButton(text="RUB")],
            [KeyboardButton(text=t(lang, "btn_main_menu"))],
        ],
        resize_keyboard=True,
    )


def direction_keyboard(currency: str, lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=f"{currency} -> UZS"),
                KeyboardButton(text=f"UZS -> {currency}"),
            ],
            [
                KeyboardButton(text=t(lang, "btn_back")),
                KeyboardButton(text=t(lang, "btn_main_menu")),
            ],
        ],
        resize_keyboard=True,
    )


def back_menu_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(text=t(lang, "btn_back")),
            KeyboardButton(text=t(lang, "btn_main_menu")),
        ]],
        resize_keyboard=True,
    )


def confirm_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_confirm"))],
            [
                KeyboardButton(text=t(lang, "btn_back")),
                KeyboardButton(text=t(lang, "btn_main_menu")),
            ],
        ],
        resize_keyboard=True,
    )


def report_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_rep_today")), KeyboardButton(text=t(lang, "btn_rep_month"))],
            [KeyboardButton(text=t(lang, "btn_rep_all")), KeyboardButton(text=t(lang, "btn_rep_excel"))],
            [KeyboardButton(text=t(lang, "btn_main_menu"))],
        ],
        resize_keyboard=True,
    )


def profile_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_edit_name"))],
            [KeyboardButton(text=t(lang, "btn_edit_phone"))],
            [KeyboardButton(text=t(lang, "btn_edit_lang"))],
            [KeyboardButton(text=t(lang, "btn_main_menu"))],
        ],
        resize_keyboard=True,
    )


def admin_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ADM_STATS), KeyboardButton(text=BTN_ADM_USERS)],
            [KeyboardButton(text=BTN_ADM_EXCEL)],
            [KeyboardButton(text=t(lang, "btn_main_menu"))],
        ],
        resize_keyboard=True,
    )