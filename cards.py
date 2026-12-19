"""Удобная работа с картами для проекта Tatarin-AI.

Внутри проекта карты продолжают храниться в совместимом формате строк:
C7, S10, HJ, DA. Этот модуль добавляет объектное представление карты,
не изменяя существующие rules.py, strategy.py и game_analyzer.py.
"""

from dataclasses import dataclass

from rules import (
    SUITS,
    RANKS,
    normalize_card,
    card_points,
    card_suit,
    card_rank,
    jack_strength,
)

# Русские названия мастей для показа игроку.
SUIT_NAMES = {
    "C": "трефы",
    "S": "пики",
    "H": "червы",
    "D": "бубны",
}

# Символы мастей для краткого отображения.
SUIT_SYMBOLS = {
    "C": "♣",
    "S": "♠",
    "H": "♥",
    "D": "♦",
}

# Названия достоинств карт для отображения.
RANK_NAMES = {
    "7": "семёрка",
    "8": "восьмёрка",
    "9": "девятка",
    "10": "десятка",
    "J": "валет",
    "Q": "дама",
    "K": "король",
    "A": "туз",
}


@dataclass(frozen=True)
class Card:
    """Неизменяемая карта, совместимая с обозначениями из rules.py."""

    code: str

    def __post_init__(self):
        # Проверяем карту и приводим её к единому верхнему регистру.
        object.__setattr__(self, "code", normalize_card(self.code))

    @property
    def suit(self):
        """Возвращает код масти: C, S, H или D."""
        return card_suit(self.code)

    @property
    def rank(self):
        """Возвращает достоинство: 7, 8, 9, 10, J, Q, K или A."""
        return card_rank(self.code)

    @property
    def points(self):
        """Возвращает количество очков карты."""
        return card_points(self.code)

    @property
    def is_jack(self):
        """Показывает, является ли карта постоянным козырём-валетом."""
        return self.rank == "J"

    @property
    def trump_strength(self):
        """Сила валета-козыря; у остальных карт значение равно нулю."""
        return jack_strength(self.code)

    @property
    def display(self):
        """Краткое отображение карты, например A♣ или 10♥."""
        return f"{self.rank}{SUIT_SYMBOLS[self.suit]}"

    @property
    def description(self):
        """Полное русское название карты."""
        return f"{RANK_NAMES[self.rank]} {SUIT_NAMES[self.suit]}"

    def __str__(self):
        # Строковое представление остаётся совместимым с остальным проектом.
        return self.code


def parse_card(value):
    """Создаёт объект Card из строки или возвращает уже готовую карту."""
    if isinstance(value, Card):
        return value
    return Card(value)


def parse_cards(values):
    """Преобразует последовательность обозначений в список объектов Card."""
    cards = [parse_card(value) for value in values]
    # Повтор одной и той же карты в одной последовательности — ошибка.
    if len({card.code for card in cards}) != len(cards):
        raise ValueError("В списке обнаружены повторяющиеся карты.")
    return cards


def cards_to_codes(cards):
    """Преобразует объекты Card обратно в строки, понятные другим модулям."""
    return [parse_card(card).code for card in cards]


def hand_points(cards):
    """Считает сумму очков карт в руке."""
    return sum(parse_card(card).points for card in cards)


def sort_cards(cards):
    """Сортирует карты по масти и достоинству для удобного отображения."""
    rank_order = {rank: index for index, rank in enumerate(RANKS)}
    parsed = parse_cards(cards)
    suit_order = {suit: index for index, suit in enumerate(SUITS)}
    parsed.sort(key=lambda card: (suit_order[card.suit], rank_order[card.rank]))
    return parsed


__all__ = [
    "Card",
    "SUIT_NAMES",
    "SUIT_SYMBOLS",
    "RANK_NAMES",
    "parse_card",
    "parse_cards",
    "cards_to_codes",
    "hand_points",
    "sort_cards",
]
