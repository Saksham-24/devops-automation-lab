def add(a, b):
    return a + b


def apply_discount(price, pct):
    if not 0 <= pct <= 100:
        raise ValueError("discount must be between 0 and 100")
    return round(price * (1 - pct / 100), 2)
