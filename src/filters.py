def filter_residences(residences, max_price):
    results = []

    for residence in residences:
        if residence["price"] > max_price:
            continue

        if residence["available"] < 1:
            continue

        results.append(residence)

    return results
