import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = "https://www.arpej.fr/fr/nos-residences/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9"
}

def get_residences():
    print("[ARPEJ] Recuperation de la page...")

    response = requests.get(URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    residences = []
    seen = set()

    for link in soup.find_all("a", href=True):
        name = link.get_text(" ", strip=True)
        href = link["href"]

        if not name or len(name) < 3:
            continue

        if "residence" not in href.lower() and "/fr/" not in href.lower():
            continue

        # Recherche du bloc contenant le prix et la disponibilite
        node = link
        context = ""

        for _ in range(5):
            if node is None:
                break

            candidate = node.get_text(" ", strip=True)

            if (
                re.search(r"\d[\d\s,.]*\s*€", candidate)
                and ("disponible" in candidate.lower() or "complet" in candidate.lower())
            ):
                context = candidate
                break

            node = node.parent

        if not context:
            continue

        price_match = re.search(
            r"(?:dès|a partir de)\s*([\d\s.,]+)\s*€",
            context,
            re.IGNORECASE
        )

        if not price_match:
            continue

        price_text = price_match.group(1).replace(" ", "").replace(",", ".")
        price = float(price_text)

        available_match = re.search(
            r"(\d+)\s+disponible",
            context,
            re.IGNORECASE
        )

        available = int(available_match.group(1)) if available_match else 0

        complete = "complet" in context.lower()

        if complete:
            available = 0

        # Recuperation indicative de la ville
        city_node = link.find_previous(["strong", "b"])
        city = city_node.get_text(" ", strip=True) if city_node else "Ile-de-France"

        full_url = urljoin(URL, href)

        if full_url in seen:
            continue

        seen.add(full_url)

        residences.append({
            "name": name,
            "city": city,
            "price": price,
            "available": available,
            "url": full_url,
            "commute_minutes": None
        })

    print(f"[ARPEJ] {len(residences)} residences detectees")

    return residences
