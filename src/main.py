import json
import sys
from pathlib import Path

from scraper import get_residences
from filters import filter_residences
from telegram import send_message, residence_alert
from database import load_database, save_database

def main():
    config = json.loads(Path("config.json").read_text(encoding="utf-8-sig"))

    print("================================")
    print("       ARPEJ NOTIFIER")
    print("================================")

    database = load_database()

    residences = get_residences()

    if not residences:
        print("[ERREUR] Aucune residence extraite.")
        print("Ne pas modifier la base de donnees.")
        sys.exit(1)

    eligible = filter_residences(
        residences,
        config["max_price"]
    )

    print(f"[FILTRE] {len(eligible)} logements disponibles sous le budget")

    previous = set(database.get("active", []))
    current = set()

    for residence in eligible:
        current.add(residence["url"])

        if residence["url"] not in previous:
            print(f"[NOUVEAU] {residence['name']} - {residence['price']} EUR")
            message = residence_alert(residence)

            # Si Telegram n'est pas configure, garder l'alerte
            # en attente au prochain passage.
            if not send_message(message):
                continue

    database["active"] = sorted(current)
    save_database(database)

    print("[OK] Surveillance terminee.")

if __name__ == "__main__":
    main()
