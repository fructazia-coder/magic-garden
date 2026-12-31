import asyncio
import datetime as dt
import logging
import socket
import time
import aiohttp
from config import RESORTS, ResortConfig
from storage import get_cached_weather, set_cached_weather

logger = logging.getLogger("weather")
OPEN_METEO_URL = "https://" + "api.open-meteo." + "com/v1/forecast"
_RAM_CACHE: dict[str, tuple[float, dict]] = {}
_LAST_GOOD: dict[str, dict] = {}
_SHARED_SESSION: aiohttp.ClientSession | None = None
_REFRESHING: set[str] = set()

def _get_session() -> aiohttp.ClientSession:
    global _SHARED_SESSION
    if _SHARED_SESSION is None or _SHARED_SESSION.closed:
        connector = aiohttp.TCPConnector(limit=16, keepalive_timeout=15, family=socket.AF_INET)
        _SHARED_SESSION = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=15, connect=10),
        )
    return _SHARED_SESSION

async def close_weather_session():
    global _SHARED_SESSION
    if _SHARED_SESSION and not _SHARED_SESSION.closed:
        await _SHARED_SESSION.close()

async def _download_resort_batch(resort: ResortConfig) -> list[dict]:
    today_iso = dt.date.today().isoformat()
    cache_key = f"batch_{resort.code}_{today_iso}"
    count = len(resort.zones)
    params = {
        "latitude": ",".join(str(resort.lat) for _ in range(count)),
        "longitude": ",".join(str(resort.lon) for _ in range(count)),
        "elevation": ",".join(str(z.elevation) for z in resort.zones),
        "current": "temperature_2m,weather_code,precipitation,rain,snowfall,cloud_cover,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,snowfall_sum,precipitation_sum,wind_speed_10m_max",
        "timezone": "Europe/Moscow",
        "forecast_days": 14,
    }
    t0 = time.perf_counter()
    try:
        async with _get_session().get(OPEN_METEO_URL, params=params) as resp:
            resp.raise_for_status()
            payload = await resp.json()
            items = payload if isinstance(payload, list) else [payload]
            wrapped = {"items": items}
            now = time.time()
            _RAM_CACHE[cache_key] = (now + 5400, wrapped)
            _LAST_GOOD[resort.code] = wrapped
            try:
                await set_cached_weather(cache_key, wrapped, ttl_seconds=5400)
            except Exception as e:
                logger.warning(f"Ошибка записи кэша БД: {e}")
            logger.info(f"OK {resort.code}: 4 высоты за {(time.perf_counter() - t0)*1000:.0f} мс")
            return items
    except Exception as e:
        logger.warning(f"Open-Meteo ({resort.code}): {type(e).__name__}: {e}")
        return _LAST_GOOD.get(resort.code, {}).get("items", [{} for _ in resort.zones])
    finally:
        _REFRESHING.discard(resort.code)

async def fetch_resort_batch(resort: ResortConfig) -> list[dict]:
    today_iso = dt.date.today().isoformat()
    cache_key = f"batch_{resort.code}_{today_iso}"
    now = time.time()

    ram = _RAM_CACHE.get(cache_key)
    if ram and ram[0] > now:
        return ram[1]["items"]

    try:
        cached = await get_cached_weather(cache_key)
        if cached and "items" in cached:
            _RAM_CACHE[cache_key] = (now + 1800, cached)
            _LAST_GOOD[resort.code] = cached
            return cached["items"]
    except Exception as e:
        logger.warning(f"Ошибка чтения кэша БД: {e}")

    if resort.code not in _REFRESHING:
        _REFRESHING.add(resort.code)
        asyncio.create_task(_download_resort_batch(resort))

    return _LAST_GOOD.get(resort.code, {}).get("items", [{} for _ in resort.zones])

async def get_resort_weather_report(resort: ResortConfig, target_date: dt.date, is_weekend_mode: bool = False) -> dict:
    iso = target_date.isoformat()
    raw_list = await fetch_resort_batch(resort)
    zones_data = []
    for z, raw in zip(resort.zones, raw_list):
        days = raw.get("daily", {}).get("time", []) if raw else []
        s = {}
        if iso in days:
            idx = days.index(iso)
            d = raw["daily"]
            s = {
                "t_min": round(d["temperature_2m_min"][idx], 1),
                "t_max": round(d["temperature_2m_max"][idx], 1),
                "snow_cm": round(d["snowfall_sum"][idx], 1),
                "wind_max_ms": round(d["wind_speed_10m_max"][idx] / 3.6, 1),
            }
        zones_data.append({"zone": z.name, "elevation": z.elevation, "summary": s})
    return {"mode": "exact", "zones": zones_data}

async def warmup_all_resorts():
    t0 = time.perf_counter()
    await asyncio.gather(*(_download_resort_batch(r) for r in RESORTS.values()), return_exceptions=True)
    logger.info(f"Фоновый прогрев всех курортов завершён за {(time.perf_counter() - t0)*1000:.0f} мс")

import json as _mg_j, pathlib as _mg_p, time as _mg_t
def extract_live_weather_now(p):
    c = p.get("current") if isinstance(p, dict) else None
    if not isinstance(c, dict) or not c:
        return None
    tm = str(c.get("time") or "")
    out = {
        "temp_c": round(float(c.get("temperature_2m", 0)), 1),
        "weather_code": c.get("weather_code"),
        "precip_mm": float(c.get("precipitation", 0)),
        "rain_mm": float(c.get("rain", 0)),
        "snow_cm_h": float(c.get("snowfall", 0)),
        "cloud_pct": int(float(c.get("cloud_cover", 50))),
        "wind_ms": round(float(c.get("wind_speed_10m", 0)) / 3.6, 1),
        "obs_hm": tm[11:16] if "T" in tm else "",
    }
    _mg_p.Path(__file__).with_name("live_now_cache.json").write_text(
        _mg_j.dumps({"saved_ts": _mg_t.time(), "now": out}, ensure_ascii=False), encoding="utf-8"
    )
    return out
_MG_ORIG_DL = _download_resort_batch
async def _download_resort_batch(*a, **kw):
    res = await _MG_ORIG_DL(*a, **kw)
    try:
        if isinstance(res, dict):
            extract_live_weather_now(res)
        elif isinstance(res, list) and res and isinstance(res[0], dict):
            extract_live_weather_now(res[0])
    except Exception:
        pass
    return res
