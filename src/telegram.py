import os
import requests

def send_message(message):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("[TELEGRAM] Identifiants absents : notification ignoree")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        },
        timeout=20
    )

    response.raise_for_status()

    print("[TELEGRAM] Notification envoyee")
    return True


def residence_alert(residence):
    commute = residence.get("commute_minutes")

    commute_text = (
        f"{commute} minutes"
        if commute is not None
        else "A verifier (trajet non encore calcule)"
    )

    return (
        "🏠 <b>NOUVELLE DISPONIBILITE ARPEJ</b>\n\n"
        f"📍 <b>Residence :</b> {residence['name']}\n"
        f"🏙 <b>Ville :</b> {residence['city']}\n"
        f"💶 <b>Loyer :</b> {residence['price']:.2f} €/mois\n"
        f"🔑 <b>Logements disponibles :</b> {residence['available']}\n"
        f"🚆 <b>Trajet :</b> {commute_text}\n\n"
        f"🔗 <a href=\"{residence['url']}\">Consulter la residence</a>\n\n"
        "⚠️ Verifie les conditions et la disponibilite avant de candidater."
    )
