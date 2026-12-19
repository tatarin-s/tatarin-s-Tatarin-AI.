"""Основные правила карточной игры «Белка» для Tatarin-AI.

Обозначения мастей: C — трефы, S — пики, H — червы, D — бубны.
Обозначения карт: C7, S10, HJ, DA.
"""

SUITS = ("C", "S", "H", "D")
RANKS = ("7", "8", "9", "10", "J", "Q", "K", "A")
CARD_POINTS = {"7": 0, "8": 0, "9": 0, "J": 2, "Q": 3,
               "K": 4, "10": 10, "A": 11}
JACK_ORDER = ("CJ", "SJ", "HJ", "DJ")
TOTAL_CARD_POINTS = 120


def make_deck(include_sevens=True):
    """Создаёт колоду из 32 карт или вариант из 28 карт без семёрок."""
    ranks = RANKS if include_sevens else tuple(r for r in RANKS if r != "7")
    return [suit + rank for suit in SUITS for rank in ranks]


def is_valid_card(card):
    """Проверяет обозначение карты."""
    if not isinstance(card, str) or len(card) < 2:
        return False
    card = card.strip().upper()
    suit, rank = card[0], card[1:]
    return suit in SUITS and rank in RANKS


def normalize_card(card):
    """Нормализует обозначение карты и сообщает об ошибке при неверном вводе."""
    if not isinstance(card, str):
        raise TypeError("Карта должна быть строкой, например C7.")
    result = card.strip().upper()
    if not is_valid_card(result):
        raise ValueError(f"Некорректная карта: {card!r}")
    return result


def card_points(card):
    """Возвращает карточные очки карты."""
    card = normalize_card(card)
    return CARD_POINTS.get(card[1:], 0)


def card_suit(card):
    """Возвращает масть карты."""
    return normalize_card(card)[0]


def card_rank(card):
    """Возвращает достоинство карты."""
    return normalize_card(card)[1:]


def jack_strength(card):
    """Возвращает силу постоянного козыря-валета; обычным картам — ноль."""
    card = normalize_card(card)
    return len(JACK_ORDER) - JACK_ORDER.index(card) if card in JACK_ORDER else 0


def validate_card_zones(hand, played, deck_size=32):
    """Проверяет карты в руке и среди сыгранных без повторов."""
    if deck_size not in (28, 32):
        raise ValueError("Размер колоды должен быть 28 или 32.")
    deck = set(make_deck(include_sevens=(deck_size == 32)))
    cards = [normalize_card(c) for c in list(hand) + list(played)]
    if any(c not in deck for c in cards):
        raise ValueError("В списке есть карта, которой нет в выбранной колоде.")
    if len(cards) != len(set(cards)):
        raise ValueError("Одна карта указана несколько раз.")
    return True


def classify_score(team_a, team_b, eggs_award=2):
    """Определяет итог раздачи; для «Яиц» используется согласованное 2 или 4 глаза.

    Функция не утверждает, что раздача автоматически завершает всю партию.
    """
    for score in (team_a, team_b):
        if isinstance(score, bool) or not isinstance(score, int) or score < 0:
            raise ValueError("Очки команды должны быть неотрицательным целым числом.")
    if team_a + team_b != TOTAL_CARD_POINTS:
        raise ValueError("Сумма очков двух команд должна быть равна 120.")
    if eggs_award not in (2, 4):
        raise ValueError("Для «Яиц» укажите 2 или 4 глаза.")
    if team_a == team_b == 60:
        return {"result": "Яйца", "winner": None, "party_points": eggs_award}
    if team_a == 120 or team_b == 120:
        winner = "A" if team_a == 120 else "B"
        return {"result": "Белка", "winner": winner, "party_points": 4}
    winner = "A" if team_a > team_b else "B"
    return {"result": "Обычная победа", "winner": winner, "party_points": 2}
