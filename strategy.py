"""Прозрачные подсказки по допустимому ходу в «Белке»."""

from rules import (
    SUITS, JACK_ORDER, normalize_card, card_suit, card_rank,
    jack_strength, card_points,
)


def legal_cards(hand, led_suit=None, allow_discard=False):
    """Возвращает допустимые карты: при наличии масти нужно ходить в масть."""
    cards = [normalize_card(card) for card in hand]
    if len(cards) != len(set(cards)):
        raise ValueError("В руке обнаружены повторяющиеся карты.")
    if led_suit is None or allow_discard:
        return cards
    led_suit = led_suit.upper()
    if led_suit not in SUITS:
        raise ValueError("Неизвестная масть хода.")
    matching = [card for card in cards if card_suit(card) == led_suit]
    return matching or cards


def trick_winner(plays, led_suit):
    """Определяет победителя взятки из пар (игрок, карта).

    Все четыре валета — постоянные козыри. Среди них порядок C > S > H > D.
    Если валетов нет, выигрывает старшая карта масти первого хода.
    """
    if not plays:
        raise ValueError("Для определения победителя нужна хотя бы одна карта.")
    normalized = [(player, normalize_card(card)) for player, card in plays]
    led_suit = led_suit.upper()
    trumps = [(p, c) for p, c in normalized if c in JACK_ORDER]
    if trumps:
        return max(trumps, key=lambda item: JACK_ORDER.index(item[1]) * -1)[0]
    led = [(p, c) for p, c in normalized if card_suit(c) == led_suit]
    if not led:
        raise ValueError("Во взятке нет карты масти первого хода.")
    rank_order = {"7": 0, "8": 1, "9": 2, "10": 3, "J": 4,
                  "Q": 5, "K": 6, "A": 7}
    return max(led, key=lambda item: rank_order[card_rank(item[1])])[0]


def recommend_move(hand, led_suit=None, partner_winning=False):
    """Даёт простую объяснимую подсказку, не выдавая её за гарантированный оптимум."""
    options = legal_cards(hand, led_suit)
    if not options:
        raise ValueError("В руке нет доступных карт.")
    # Если партнёр уже выигрывает, стараемся сохранить сильные карты.
    if partner_winning:
        chosen = min(options, key=lambda c: (jack_strength(c), card_points(c)))
        reason = "Партнёр уже выигрывает: сохраняем более сильные карты."
    else:
        # При отсутствии данных о взятке выбираем карту с наименьшей ценностью.
        chosen = min(options, key=lambda c: (jack_strength(c), card_points(c)))
        reason = "Выбрана карта с небольшой ценностью; это базовая эвристика."
    return {"card": chosen, "reason": reason, "legal_cards": options}
