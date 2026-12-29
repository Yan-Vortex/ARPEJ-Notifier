import json
import sys
from pathlib import Path

from scraper import get_residences
from filters import filter_residences
from telegram import send_message, residence_alert
from database import load_database, save_database


def main():
    config = json.loads(
        Path("config.json").read_text(encoding="utf-8-sig")
    )

    print("================================")
    print("       ARPEJ NOTIFIER")
    print("================================")

    database = load_database()
    residences = get_residences()

    if not residences:
        print("[ERREUR] Aucune residence extraite.")
        sys.exit(1)

    eligible = filter_residences(
        residences,
        config["max_price"],
        config["allowed_cities"]
    )

    print(
        f"[FILTRE] {len(eligible)} disponibilites "
        "correspondent aux criteres."
    )

    previous = set(database.get("active", []))
    current = set()

    for residence in eligible:
        url = residence["url"]

        if url in previous:
            current.add(url)
            continue

        print(
            f"[NOUVEAU] {residence['name']} - "
            f"{residence['city']} - "
            f"{residence['price']} EUR"
        )

        message = residence_alert(residence)

        if send_message(message):
            current.add(url)
            print("[TELEGRAM] Alerte envoyee.")
        else:
            print("[TELEGRAM] Echec : nouvelle tentative au prochain passage.")

    database["active"] = sorted(current)
    save_database(database)

    print("[OK] Surveillance terminee.")


if __name__ == "__main__":
    main()
