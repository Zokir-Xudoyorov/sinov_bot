SUPPORTED_LANGS = ("uz", "ru", "en")

LANG_LABELS = {
    "uz": "🇺🇿 O'zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}

TEXTS = {
    "uz": {
        "btn_rates": "💱 Valyuta kursi",
        "btn_exchange": "🔄 Ayirboshlash",
        "btn_report": "📊 Hisobot",
        "btn_profile": "👤 Profil",
        "btn_main_menu": "🏠 Bosh menyu",
        "btn_back": "⬅️ Orqaga",
        "btn_confirm": "✅ Tasdiqlash",
        "btn_phone": "📱 Telefon raqamni yuborish",
        "btn_rep_today": "📅 Bugungi",
        "btn_rep_month": "📆 Shu oylik",
        "btn_rep_all": "📋 Barchasi",
        "btn_rep_excel": "📥 Excel (.xlsx) yuklab olish",
        "btn_edit_name": "✏️ Ism-familiyani o'zgartirish",
        "btn_edit_phone": "📱 Telefon raqamni o'zgartirish",
        "btn_edit_lang": "🌐 Tilni o'zgartirish",
        "btn_adm_stats": "📈 Umumiy statistika",
        "btn_adm_users": "👥 Foydalanuvchilar",
        "btn_adm_excel": "📥 Barcha hisobotlar (Excel)",
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Til o'zgartirildi: {lang_label}",
        "need_reg": "Botdan foydalanish uchun avval ro'yxatdan o'ting.\n\nIsm va familiyangizni kiriting:",
        "welcome_back": "Xush kelibsiz, {name}!\nKerakli bo'limni tanlang:",
        "reg_ask_phone": "Endi pastdagi tugma orqali telefon raqamingizni yuboring:",
        "reg_done": "Ro'yxatdan muvaffaqiyatli o'tdingiz, {name}!\nKerakli bo'limni tanlang:",
        "reg_phone_invalid": "Iltimos, pastdagi '📱 Telefon raqamni yuborish' tugmasini bosing.",
        "main_menu": "Bosh menyu:",
        "rates_err": "Valyuta kurslarini olib bo'lmadi. Birozdan so'ng qayta urinib ko'ring.",
        "rates_title": "💱 <b>Real vaqtdagi valyuta kurslari</b>\n🏦 Manba: {source}\n",
        "rates_date": "\n🕒 Sana: {date}",
        "ask_currency": "Qaysi valyutani ayirboshlamoqchisiz?",
        "currency_invalid": "Iltimos, tugmalardan birini tanlang (USD, EUR yoki RUB):",
        "ask_direction": "{rate_line}{currency} uchun ayirboshlash yo'nalishini tanlang:",
        "dir_invalid": "Iltimos, tugmalardan birini tanlang:",
        "ask_amount": "Ayirboshlamoqchi bo'lgan summani kiriting ({from_curr}):",
        "ask_amount_again": "Summani qaytadan kiriting ({from_curr}):",
        "amount_invalid": "Iltimos, 0 dan katta to'g'ri raqam kiriting (masalan: 1000000):",
        "preview_to_curr": (
            "📥 Kiritilgan summa: <b>{inp} so'm</b>\n"
            "📈 Kurs ({source}): 1 {curr} = {rate} so'm\n"
            "📤 Natija: <b>{out} {curr}</b>\n\n"
            "Ayirboshlashni tasdiqlaysizmi?"
        ),
        "preview_to_uzs": (
            "📥 Kiritilgan summa: <b>{inp} {curr}</b>\n"
            "📉 Kurs ({source}): 1 {curr} = {rate} so'm\n"
            "📤 Natija: <b>{out} so'm</b>\n\n"
            "Ayirboshlashni tasdiqlaysizmi?"
        ),
        "confirm_done_to_curr": "✅ Siz <b>{inp} so'm</b>ni <b>{out} {curr}</b> ga ayirboshladingiz!",
        "confirm_done_to_uzs": "✅ Siz <b>{inp} {curr}</b>ni <b>{out} so'm</b> ga ayirboshladingiz!",
        "confirm_invalid": "Iltimos, '✅ Tasdiqlash', '⬅️ Orqaga' yoki '🏠 Bosh menyu' tugmasini bosing.",
        "rep_today": "Bugungi hisobot",
        "rep_month": "Shu oylik hisobot",
        "rep_all": "Barcha hisobotlar",
        "rep_empty": "📊 <b>{label}</b>\n\nBu davr uchun ayirboshlash amallari topilmadi.",
        "rep_header": "📊 <b>{label}</b> (jami: {count} ta):\n",
        "rep_more": "\n<i>...yana {extra} ta amal Excel faylida to'liq ko'rinadi.</i>",
        "rep_totals_title": "\n📌 <b>Umumiy statistika:</b>",
        "rep_totals_line": "{flag} <b>{code}</b>: jami {total} (olindi: {bought} | sotildi: {sold})",
        "rep_no_data": "Ma'lumot yo'q.",
        "excel_empty": "Eksport qilish uchun ushbu davrda ma'lumot mavjud emas.",
        "excel_caption": "📥 Hisobot ({label}) — jami {count} ta amal.",
        "profile_card": (
            "👤 <b>Profilingiz</b>\n\n"
            "• Ism-familiya: <b>{name}</b>\n"
            "• Telefon: <b>{phone}</b>\n"
            "• Til: <b>{lang_label}</b>\n"
            "• Ro'yxatdan o'tgan sana: {reg_at}"
        ),
        "edit_name_ask": "Yangi ism va familiyangizni kiriting:",
        "edit_name_done": "✅ Ism-familiyangiz muvaffaqiyatli yangilandi!",
        "edit_phone_ask": "Yangi telefon raqamingizni tugma orqali yuboring (yoki +998... ko'rinishida yozing):",
        "edit_phone_invalid": "Noto'g'ri raqam! Masalan +998901234567 deb yozing yoki tugmani bosing:",
        "edit_phone_done": "✅ Telefon raqamingiz yangilandi!",
        "no_admin": "⛔ Sizda admin huquqi yo'q.",
        "id_msg": "Sizning Telegram ID raqamingiz: <code>{uid}</code>\nAdmin panel uchun buni .env faylida <code>ADMIN_ID=...</code> qilib saqlang.",
        "uzs_label": "so'm (UZS)",
        "excel_sheet_report": "Hisobot",
        "excel_sheet_stats": "Umumiy statistika",
        "excel_headers": ["№", "Sana va vaqt", "Valyuta", "Yo'nalish", "Kiritilgan summa", "Natija summa", "Kurs (so'm)"],
        "excel_user_lbl": "Foydalanuvchi:",
        "excel_period_lbl": "Davr:",
        "excel_count_lbl": "Jami amallar soni:",
        "excel_stat_headers": ["Valyuta", "Sotib olingan (UZS->Val)", "Sotilgan (Val->UZS)", "Jami aylanma"],
    },
    "ru": {
        "btn_rates": "💱 Курсы валют",
        "btn_exchange": "🔄 Обмен",
        "btn_report": "📊 Отчёт",
        "btn_profile": "👤 Профиль",
        "btn_main_menu": "🏠 Главное меню",
        "btn_back": "⬅️ Назад",
        "btn_confirm": "✅ Подтвердить",
        "btn_phone": "📱 Отправить номер",
        "btn_rep_today": "📅 Сегодня",
        "btn_rep_month": "📆 За месяц",
        "btn_rep_all": "📋 Все",
        "btn_rep_excel": "📥 Скачать Excel (.xlsx)",
        "btn_edit_name": "✏️ Изменить ФИО",
        "btn_edit_phone": "📱 Изменить телефон",
        "btn_edit_lang": "🌐 Изменить язык",
        "btn_adm_stats": "📈 Общая статистика",
        "btn_adm_users": "👥 Пользователи",
        "btn_adm_excel": "📥 Все отчёты (Excel)",
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Язык изменён: {lang_label}",
        "need_reg": "Для использования бота пройдите регистрацию.\n\nВведите имя и фамилию:",
        "welcome_back": "Добро пожаловать, {name}!\nВыберите раздел:",
        "reg_ask_phone": "Теперь отправьте номер телефона кнопкой ниже:",
        "reg_done": "Регистрация завершена, {name}!\nВыберите раздел:",
        "reg_phone_invalid": "Нажмите кнопку «📱 Отправить номер» ниже.",
        "main_menu": "Главное меню:",
        "rates_err": "Не удалось получить курсы валют. Попробуйте позже.",
        "rates_title": "💱 <b>Курсы валют в реальном времени</b>\n🏦 Источник: {source}\n",
        "rates_date": "\n🕒 Дата: {date}",
        "ask_currency": "Какую валюту хотите обменять?",
        "currency_invalid": "Выберите валюту кнопкой (USD, EUR или RUB):",
        "ask_direction": "{rate_line}Выберите направление обмена для {currency}:",
        "dir_invalid": "Выберите вариант на клавиатуре:",
        "ask_amount": "Введите сумму для обмена ({from_curr}):",
        "ask_amount_again": "Введите сумму заново ({from_curr}):",
        "amount_invalid": "Введите корректное число больше 0 (например: 1000000):",
        "preview_to_curr": (
            "📥 Сумма: <b>{inp} сум</b>\n"
            "📈 Курс ({source}): 1 {curr} = {rate} сум\n"
            "📤 Итого: <b>{out} {curr}</b>\n\n"
            "Подтвердить обмен?"
        ),
        "preview_to_uzs": (
            "📥 Сумма: <b>{inp} {curr}</b>\n"
            "📉 Курс ({source}): 1 {curr} = {rate} сум\n"
            "📤 Итого: <b>{out} сум</b>\n\n"
            "Подтвердить обмен?"
        ),
        "confirm_done_to_curr": "✅ Вы обменяли <b>{inp} сум</b> на <b>{out} {curr}</b>!",
        "confirm_done_to_uzs": "✅ Вы обменяли <b>{inp} {curr}</b> на <b>{out} сум</b>!",
        "confirm_invalid": "Нажмите «✅ Подтвердить», «⬅️ Назад» или «🏠 Главное меню».",
        "rep_today": "Отчёт за сегодня",
        "rep_month": "Отчёт за месяц",
        "rep_all": "Все отчёты",
        "rep_empty": "📊 <b>{label}</b>\n\nЗа этот период операций не найдено.",
        "rep_header": "📊 <b>{label}</b> (всего: {count}):\n",
        "rep_more": "\n<i>...ещё {extra} операций доступно в Excel-файле.</i>",
        "rep_totals_title": "\n📌 <b>Общая статистика:</b>",
        "rep_totals_line": "{flag} <b>{code}</b>: всего {total} (куплено: {bought} | продано: {sold})",
        "rep_no_data": "Нет данных.",
        "excel_empty": "Нет данных для экспорта за выбранный период.",
        "excel_caption": "📥 Отчёт ({label}) — всего {count} операций.",
        "profile_card": (
            "👤 <b>Ваш профиль</b>\n\n"
            "• ФИО: <b>{name}</b>\n"
            "• Телефон: <b>{phone}</b>\n"
            "• Язык: <b>{lang_label}</b>\n"
            "• Дата регистрации: {reg_at}"
        ),
        "edit_name_ask": "Введите новые имя и фамилию:",
        "edit_name_done": "✅ ФИО успешно обновлено!",
        "edit_phone_ask": "Отправьте новый номер кнопкой или введите в формате +998...:",
        "edit_phone_invalid": "Некорректный номер! Введите например +998901234567 или нажмите кнопку:",
        "edit_phone_done": "✅ Номер телефона обновлён!",
        "no_admin": "⛔ У вас нет прав администратора.",
        "id_msg": "Ваш Telegram ID: <code>{uid}</code>\nСохраните его в .env как <code>ADMIN_ID=...</code>.",
        "uzs_label": "сум (UZS)",
        "excel_sheet_report": "Отчёт",
        "excel_sheet_stats": "Общая статистика",
        "excel_headers": ["№", "Дата и время", "Валюта", "Направление", "Сумма ввода", "Результат", "Курс (сум)"],
        "excel_user_lbl": "Пользователь:",
        "excel_period_lbl": "Период:",
        "excel_count_lbl": "Всего операций:",
        "excel_stat_headers": ["Валюта", "Куплено (UZS->Val)", "Продано (Val->UZS)", "Оборот"],
    },
    "en": {
        "btn_rates": "💱 Exchange rates",
        "btn_exchange": "🔄 Exchange",
        "btn_report": "📊 Report",
        "btn_profile": "👤 Profile",
        "btn_main_menu": "🏠 Main menu",
        "btn_back": "⬅️ Back",
        "btn_confirm": "✅ Confirm",
        "btn_phone": "📱 Share phone number",
        "btn_rep_today": "📅 Today",
        "btn_rep_month": "📆 This month",
        "btn_rep_all": "📋 All",
        "btn_rep_excel": "📥 Download Excel (.xlsx)",
        "btn_edit_name": "✏️ Edit full name",
        "btn_edit_phone": "📱 Edit phone number",
        "btn_edit_lang": "🌐 Change language",
        "btn_adm_stats": "📈 Overall stats",
        "btn_adm_users": "👥 Users",
        "btn_adm_excel": "📥 All reports (Excel)",
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Language updated: {lang_label}",
        "need_reg": "Please register before using the bot.\n\nEnter your full name:",
        "welcome_back": "Welcome, {name}!\nChoose a section:",
        "reg_ask_phone": "Now share your phone number using the button below:",
        "reg_done": "Registration complete, {name}!\nChoose a section:",
        "reg_phone_invalid": "Please tap the '📱 Share phone number' button below.",
        "main_menu": "Main menu:",
        "rates_err": "Failed to fetch exchange rates. Please try again later.",
        "rates_title": "💱 <b>Live exchange rates</b>\n🏦 Source: {source}\n",
        "rates_date": "\n🕒 Date: {date}",
        "ask_currency": "Which currency would you like to exchange?",
        "currency_invalid": "Please choose a button (USD, EUR, or RUB):",
        "ask_direction": "{rate_line}Choose exchange direction for {currency}:",
        "dir_invalid": "Please choose an option from the keyboard:",
        "ask_amount": "Enter the amount to exchange ({from_curr}):",
        "ask_amount_again": "Enter the amount again ({from_curr}):",
        "amount_invalid": "Enter a valid number greater than 0 (e.g., 1000000):",
        "preview_to_curr": (
            "📥 Amount: <b>{inp} UZS</b>\n"
            "📈 Rate ({source}): 1 {curr} = {rate} UZS\n"
            "📤 Result: <b>{out} {curr}</b>\n\n"
            "Confirm exchange?"
        ),
        "preview_to_uzs": (
            "📥 Amount: <b>{inp} {curr}</b>\n"
            "📉 Rate ({source}): 1 {curr} = {rate} UZS\n"
            "📤 Result: <b>{out} UZS</b>\n\n"
            "Confirm exchange?"
        ),
        "confirm_done_to_curr": "✅ You exchanged <b>{inp} UZS</b> for <b>{out} {curr}</b>!",
        "confirm_done_to_uzs": "✅ You exchanged <b>{inp} {curr}</b> for <b>{out} UZS</b>!",
        "confirm_invalid": "Please tap '✅ Confirm', '⬅️ Back', or '🏠 Main menu'.",
        "rep_today": "Today's report",
        "rep_month": "This month's report",
        "rep_all": "All reports",
        "rep_empty": "📊 <b>{label}</b>\n\nNo exchanges found for this period.",
        "rep_header": "📊 <b>{label}</b> (total: {count}):\n",
        "rep_more": "\n<i>...{extra} more entries are included in the Excel file.</i>",
        "rep_totals_title": "\n📌 <b>Overall statistics:</b>",
        "rep_totals_line": "{flag} <b>{code}</b>: total {total} (bought: {bought} | sold: {sold})",
        "rep_no_data": "No data.",
        "excel_empty": "No data to export for the selected period.",
        "excel_caption": "📥 Report ({label}) — {count} entries.",
        "profile_card": (
            "👤 <b>Your profile</b>\n\n"
            "• Full name: <b>{name}</b>\n"
            "• Phone: <b>{phone}</b>\n"
            "• Language: <b>{lang_label}</b>\n"
            "• Registered at: {reg_at}"
        ),
        "edit_name_ask": "Enter your new full name:",
        "edit_name_done": "✅ Full name updated!",
        "edit_phone_ask": "Share your new phone number via button or type it (e.g. +998...):",
        "edit_phone_invalid": "Invalid number! Type e.g. +998901234567 or use the button:",
        "edit_phone_done": "✅ Phone number updated!",
        "no_admin": "⛔ You do not have admin access.",
        "id_msg": "Your Telegram ID: <code>{uid}</code>\nSave it in .env as <code>ADMIN_ID=...</code>.",
        "uzs_label": "UZS",
        "excel_sheet_report": "Report",
        "excel_sheet_stats": "Overall stats",
        "excel_headers": ["#", "Date & time", "Currency", "Direction", "Input amount", "Result amount", "Rate (UZS)"],
        "excel_user_lbl": "User:",
        "excel_period_lbl": "Period:",
        "excel_count_lbl": "Total entries:",
        "excel_stat_headers": ["Currency", "Bought (UZS->Curr)", "Sold (Curr->UZS)", "Total volume"],
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    pack = TEXTS.get(lang, TEXTS["uz"])
    template = pack.get(key, TEXTS["uz"][key])
    return template.format(**kwargs) if kwargs else template


def all_translations_for(key: str) -> set[str]:
    return {TEXTS[code][key] for code in SUPPORTED_LANGS if key in TEXTS[code]}