import asyncio
import logging
import socket
import time
import aiohttp

CBU_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
ER_API_URL = "https://open.er-api.com/v6/latest/USD"
CDN_API_URL = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json"

TARGET_CURRENCIES = ("USD", "EUR", "RUB")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
}

CACHE_TTL = 600  # 10 daqiqa (soniyada)
_cached_rates: dict | None = None
_cached_at: float = 0.0
_cache_lock = asyncio.Lock()


def _parse_float(value, fallback: float = 0.0) -> float:
    try:
        return float(str(value).replace(" ", "").replace(",", "."))
    except (TypeError, ValueError):
        return fallback


async def _fetch_cbu(session: aiohttp.ClientSession) -> dict | None:
    try:
        timeout = aiohttp.ClientTimeout(total=6, connect=4)
        async with session.get(CBU_URL, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = await resp.json(content_type=None)
            rates = {}
            for item in data:
                code = item.get("Ccy")
                if code in TARGET_CURRENCIES:
                    nominal = _parse_float(item.get("Nominal"), 1.0) or 1.0
                    rate = _parse_float(item.get("Rate")) / nominal
                    rates[code] = {
                        "title": item.get("CcyNm_UZ", code),
                        "cb": rate,
                        "buy": rate,
                        "sell": rate,
                        "date": item.get("Date", ""),
                        "source": "Markaziy bank (cbu.uz)",
                    }
            return rates if len(rates) == len(TARGET_CURRENCIES) else None
    except Exception as e:
        logging.warning("CBU dan olib bo'lmadi: %r", e)
        return None


async def _fetch_er_api(session: aiohttp.ClientSession) -> dict | None:
    try:
        timeout = aiohttp.ClientTimeout(total=8, connect=4)
        async with session.get(ER_API_URL, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = await resp.json(content_type=None)
            r = data.get("rates", {})
            uzs_per_usd = _parse_float(r.get("UZS"))
            if not uzs_per_usd:
                return None

            date_str = str(data.get("time_last_update_utc", ""))[:16]
            values = {
                "USD": uzs_per_usd,
                "EUR": uzs_per_usd / _parse_float(r.get("EUR"), 1.0),
                "RUB": uzs_per_usd / _parse_float(r.get("RUB"), 1.0),
            }
            return {
                code: {
                    "title": code,
                    "cb": round(val, 2),
                    "buy": round(val, 2),
                    "sell": round(val, 2),
                    "date": date_str,
                    "source": "ExchangeRate-API",
                }
                for code, val in values.items()
            }
    except Exception as e:
        logging.warning("ExchangeRate-API dan olib bo'lmadi: %r", e)
        return None


async def _fetch_cdn_api(session: aiohttp.ClientSession) -> dict | None:
    try:
        timeout = aiohttp.ClientTimeout(total=8, connect=4)
        async with session.get(CDN_API_URL, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = await resp.json(content_type=None)
            r = data.get("usd", {})
            uzs_per_usd = _parse_float(r.get("uzs"))
            if not uzs_per_usd:
                return None

            date_str = data.get("date", "")
            values = {
                "USD": uzs_per_usd,
                "EUR": uzs_per_usd / _parse_float(r.get("eur"), 1.0),
                "RUB": uzs_per_usd / _parse_float(r.get("rub"), 1.0),
            }
            return {
                code: {
                    "title": code,
                    "cb": round(val, 2),
                    "buy": round(val, 2),
                    "sell": round(val, 2),
                    "date": date_str,
                    "source": "Currency API (CDN)",
                }
                for code, val in values.items()
            }
    except Exception as e:
        logging.warning("CDN API dan olib bo'lmadi: %r", e)
        return None


async def get_nbu_rates(force_refresh: bool = False) -> dict | None:
    global _cached_rates, _cached_at

    if not force_refresh and _cached_rates and (time.time() - _cached_at) < CACHE_TTL:
        return _cached_rates

    async with _cache_lock:
        if not force_refresh and _cached_rates and (time.time() - _cached_at) < CACHE_TTL:
            return _cached_rates

        connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
        async with aiohttp.ClientSession(
            headers=HEADERS, connector=connector, trust_env=True
        ) as session:
            for fetcher in (_fetch_cbu, _fetch_er_api, _fetch_cdn_api):
                rates = await fetcher(session)
                if rates:
                    _cached_rates = rates
                    _cached_at = time.time()
                    return rates

    return _cached_rates  # Internet vaqtincha uzilsa ham eski keshni qaytaradi