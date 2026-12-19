import re

_NAME_RE = re.compile(
    r"^[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ]+(?:['’`-][A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ]+)*$"
)
_BLOCKED_SUBSTRINGS = ("http://", "https://", "www.", "t.me/", "@", "/")

_ERRORS = {
    "uz": {
        "length": "Ism va familiyani to'liq kiriting (kamida 5 ta belgi).",
        "blocked": "Havola, @username yoki buyruq kiritmang. Faqat ism va familiya yozing.",
        "one_word": "Iltimos, ism va familiyani alohida kiriting (masalan: Azizbek Karimov).",
        "too_many": "Juda ko'p so'z kiritildi. Faqat ism va familiyangizni yozing.",
        "short_part": "Ism yoki familiya kamida 2 ta harfdan iborat bo'lishi kerak.",
        "invalid_chars": "Ismda raqam yoki ortiqcha belgilar bo'lmasligi kerak (masalan: Azizbek Karimov).",
        "repeat": "Ism va familiyada bir xil harflar ketma-ket takrorlanmasin.",
    },
    "ru": {
        "length": "Введите имя и фамилию полностью (минимум 5 символов).",
        "blocked": "Не вводите ссылки, @username или команды. Укажите только имя и фамилию.",
        "one_word": "Введите имя и фамилию раздельно (например: Иван Петров).",
        "too_many": "Слишком много слов. Укажите только имя и фамилию.",
        "short_part": "Имя или фамилия должны содержать минимум 2 буквы.",
        "invalid_chars": "В имени не должно быть цифр или лишних символов (например: Иван Петров).",
        "repeat": "Избегайте повторяющихся подряд символов в имени.",
    },
    "en": {
        "length": "Enter your full name (at least 5 characters).",
        "blocked": "Do not enter links, @usernames, or commands. Use your name only.",
        "one_word": "Please enter both first and last name (e.g., Alex Morgan).",
        "too_many": "Too many words. Enter only your first and last name.",
        "short_part": "Each name part must be at least 2 letters long.",
        "invalid_chars": "Name cannot contain numbers or extra symbols (e.g., Alex Morgan).",
        "repeat": "Avoid repeating the same character consecutively.",
    },
}


def validate_full_name(raw_text: str, lang: str = "uz") -> tuple[bool, str]:
    err = _ERRORS.get(lang, _ERRORS["uz"])
    text = " ".join((raw_text or "").strip().split())

    if len(text) < 5 or len(text) > 80:
        return False, err["length"]

    lowered = text.lower()
    if any(bad in lowered for bad in _BLOCKED_SUBSTRINGS):
        return False, err["blocked"]

    if re.search(r"(.)\1{3,}", lowered):
        return False, err["repeat"]

    parts = text.split(" ")
    if len(parts) < 2:
        return False, err["one_word"]
    if len(parts) > 4:
        return False, err["too_many"]

    cleaned: list[str] = []
    for part in parts:
        if len(part) < 2:
            return False, err["short_part"]
        if not _NAME_RE.match(part):
            return False, err["invalid_chars"]
        cleaned.append(part[0].upper() + part[1:].lower())

    return True, " ".join(cleaned)