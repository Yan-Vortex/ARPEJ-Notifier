import unicodedata


def normalize(text):
    text = str(text or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(
        c for c in text
        if unicodedata.category(c) != "Mn"
    )
    return " ".join(
        text.replace("-", " ").replace("'", " ").split()
    )


def filter_residences(residences, max_price, allowed_cities):
    results = []

    cities = {normalize(city) for city in allowed_cities}

    for residence in residences:
        if residence["price"] > max_price:
            continue

        if residence["available"] < 1:
            continue

        residence_city = normalize(residence.get("city", ""))

        if residence_city not in cities:
            continue

        results.append(residence)

    return results
