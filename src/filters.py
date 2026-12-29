import unicodedata


def normalize(text):
    text = str(text or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text.replace("-", " ").replace("'", " ")


def filter_residences(residences, max_price, allowed_cities):
    results = []

    cities = [normalize(city) for city in allowed_cities]

    for residence in residences:
        if residence["price"] > max_price:
            continue

        if residence["available"] < 1:
            continue

        residence_city = normalize(residence.get("city", ""))

        if not any(city in residence_city or residence_city in city
                   for city in cities if city):
            continue

        results.append(residence)

    return results
