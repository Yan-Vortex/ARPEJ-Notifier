import re
import requests
from bs4 import BeautifulSoup

URL = "https://www.arpej.fr/fr/nos-residences/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9"
}


def get_residences():
    print("[ARPEJ] Recuperation du catalogue...")

    response = requests.get(URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    residences = []
    seen = set()

    items = soup.select("li.residences-index__item")

    for item in items:
        link = item.find("a", href=True)

        if not link:
            continue

        name = link.get_text(" ", strip=True)
        url = link["href"]

        city_block = item.find_parent("li", class_="residences-index__city")

        if not city_block:
            continue

        city_element = city_block.select_one(
            ".residences-index__city-name"
        )

        if not city_element:
            continue

        city = city_element.get_text(" ", strip=True)

        meta = " ".join(
            element.get_text(" ", strip=True)
            for element in item.select(".residences-index__meta")
        )

        price_match = re.search(
            r"dès\s*([\d\s\u00a0,.]+)\s*€",
            meta,
            re.IGNORECASE
        )

        if not price_match:
            continue

        price_text = price_match.group(1)
        price_text = price_text.replace(" ", "").replace("\u00a0", "")
        price_text = price_text.replace(",", ".")

        try:
            price = float(price_text)
        except ValueError:
            continue

        available_match = re.search(
            r"(\d+)\s+disponible",
            meta,
            re.IGNORECASE
        )

        available = int(available_match.group(1)) if available_match else 0

        if "complet" in meta.lower():
            available = 0

        if url in seen:
            continue

        seen.add(url)

        residences.append({
            "name": name,
            "city": city,
            "price": price,
            "available": available,
            "url": url,
            "commute_minutes": None
        })

    print(f"[ARPEJ] {len(residences)} residences detectees")

    return residences
