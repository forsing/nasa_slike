# https://www.nasa.gov/

from datetime import date, timedelta
from pathlib import Path

import httpx


def get_apod_data(api_key: str, day: date | None = None) -> dict:
    """
    Get the APOD(Astronomical Picture of the day) data
    Get your API Key from: https://api.nasa.gov/
    day=None → današnji (najnoviji).
    """
    url = "https://api.nasa.gov/planetary/apod"
    params: dict = {"api_key": api_key}
    if day is not None:
        params["date"] = day.isoformat()
    return httpx.get(url, params=params, timeout=10).json()


def get_recent_apods(api_key: str, days: int = 7) -> list[dict]:
    """Najnoviji APOD-ovi: od (danas − days+1) do danas, noviji prvi."""
    end = date.today()
    start = end - timedelta(days=max(days, 1) - 1)
    url = "https://api.nasa.gov/planetary/apod"
    data = httpx.get(
        url,
        params={
            "api_key": api_key,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
        },
        timeout=30,
    ).json()
    if isinstance(data, dict):
        return [data]
    return sorted(data, key=lambda x: x.get("date", ""), reverse=True)


def save_apod(api_key: str, path: str = ".", day: date | None = None) -> dict:
    apod_data = get_apod_data(api_key, day=day)
    if apod_data.get("media_type") != "image":
        return apod_data
    img_url = apod_data["url"]
    img_name = img_url.split("/")[-1]
    response = httpx.get(img_url, timeout=10)

    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / img_name, "wb+") as img_file:
        img_file.write(response.content)
    del response
    return apod_data


def save_recent_apods(api_key: str, path: str = ".", days: int = 7) -> list[dict]:
    """Sačuvaj najnovije APOD slike (preskoči video)."""
    saved = []
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    for apod in get_recent_apods(api_key, days=days):
        if apod.get("media_type") != "image":
            print(f"skip {apod.get('date')}: media_type={apod.get('media_type')}")
            continue
        img_url = apod["url"]
        img_name = f"{apod.get('date', 'unknown')}_{img_url.split('/')[-1]}"
        response = httpx.get(img_url, timeout=30)
        with open(out / img_name, "wb+") as img_file:
            img_file.write(response.content)
        del response
        print(f"saved {img_name} | {apod.get('title')}")
        saved.append(apod)
    return saved


def get_archive_data(query: str, year_start: int | None = None) -> dict:
    """
    Get the data of a particular query from NASA archives.
    year_start → filtrira novije (npr. 2025/2026).
    """
    url = "https://images-api.nasa.gov/search"
    params: dict = {"q": query, "media_type": "image"}
    if year_start is not None:
        params["year_start"] = year_start
    return httpx.get(url, params=params, timeout=10).json()


if __name__ == "__main__":
    API_KEY = "feofczgkfmmNsIV5faUEyev49YRxHXTndQYfYet1"
    out_dir = Path(__file__).resolve().parent / "nasa_apod_latest"

    print("=== najnoviji APOD-ovi (7 dana) ===")
    recent = save_recent_apods(API_KEY, path=str(out_dir), days=7)
    print(f"sačuvano: {len(recent)} → {out_dir}")
    print()

    print("=== NASA archive (novije) ===")
    items = get_archive_data("earth", year_start=2025)["collection"]["items"]
    for item in items[:5]:
        data0 = item["data"][0]
        print(data0.get("date_created"), "|", data0.get("title"))



"""
=== najnoviji APOD-ovi (7 dana) ===
saved 2026-07-18_ShadowandRainbow_Loschiavo1024.jpg | Shadow and Rainbow
saved 2026-07-17_10P_Tempel2_20260711_DEBartlett1024.jpg | The Dust Trail of Comet Tempel 2
saved 2026-07-16_ngc300_1024.jpg | NGC 300: A Cosmic Gemstone with Stars and Gas Clouds
saved 2026-07-15_red_sprite_700.jpg | Gigantic Jet Over the Tatacoa Desert
saved 2026-07-14_Torifune_JAXA_960.jpg | Double Lobed Asteroid Torifune
skip 2026-07-13: media_type=video
saved 2026-07-12_NGC474_CfhtCoelum_960.jpg | Galaxy NGC 474: Shells and Star Streams
sačuvano: 6 → /Users/4c/Desktop/GHQ/qiskit7/nasa_apod_latest

=== NASA archive (novije) ===
2026-04-03T00:00:00Z | A Sliver of Earth
2026-04-02T00:00:00Z | Earth in View
2026-04-03T00:00:00Z | Crescent Earth
2026-04-03T00:00:00Z | Eyes on Earth
2026-04-03T00:00:00Z | A Peek at Earth
"""



"""
NASA APOD + image archive preko httpx; 
u __main__ je hardkodovan API ključ

Vuče poslednjih 7 APOD (noviji prvi) u /nasa_apod_latest/, plus 5 novijih iz archive (earth, od 2025).

Koristi date.today(), pa uvek vuče poslednjih 7 dana od tog trenutka.

Ne radi sama u pozadini (nema cron). 
Stari fajlovi u nasa_apod_latest/ ostaju dok ih ne obrišeš.
"""
