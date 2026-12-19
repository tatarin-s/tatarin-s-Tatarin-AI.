"""Связующий модуль игрового помощника Tatarin-AI.

Модуль объединяет допустимые ходы, подсказку стратегии, сведения
об известных картах и русское отображение карт. Он помогает игроку
принимать решение, но не играет вместо человека и не угадывает скрытые карты.
"""

from cards import Card, parse_card, parse_cards
from game_analyzer import GameAnalyzer
from strategy import legal_cards, recommend_move, trick_winner


# Формы мастей для естественного русского названия карты.
SUIT_NAME_FOR_CARD = {
    "C": "треф",
    "S": "пик",
    "H": "червей",
    "D": "бубен",
}


def russian_card_name(value):
    """Возвращает название карты в естественной русской форме."""
    card = parse_card(value)
    from cards import RANK_NAMES
    return f"{RANK_NAMES[card.rank]} {SUIT_NAME_FOR_CARD[card.suit]}"


class AIBattleAssistant:
    """Помощник для анализа текущего хода и взятки."""

    def __init__(self, hand, played=None, deck_size=32, opponent_hand_size=8):
        # Преобразуем руку в проверенные объекты карт.
        self.hand = parse_cards(hand)
        self.played = [parse_card(card) for card in (played or [])]

        # Анализатор проверяет размер колоды, повторы и известные карты.
        self.analyzer = GameAnalyzer(
            [card.code for card in self.hand],
            [card.code for card in self.played],
            deck_size=deck_size,
            opponent_hand_size=opponent_hand_size,
        )

    def legal_options(self, led_suit=None):
        """Возвращает разрешённые карты в виде объектов Card."""
        codes = legal_cards(
            [card.code for card in self.hand],
            led_suit=led_suit,
        )
        return [Card(code) for code in codes]

    def recommend(self, led_suit=None, partner_winning=False):
        """Возвращает подсказку с кодом карты и понятным русским текстом."""
        result = recommend_move(
            [card.code for card in self.hand],
            led_suit=led_suit,
            partner_winning=partner_winning,
        )
        card = Card(result["card"])

        if partner_winning:
            reason = "Партнёр уже выигрывает взятку: постарайтесь сохранить сильные карты."
        else:
            reason = "Базовая подсказка: выбрана карта с небольшой игровой ценностью."

        return {
            "card": card.code,
            "card_name": russian_card_name(card),
            "display": card.display,
            "text": f"Рекомендуется сыграть: {russian_card_name(card)} ({card.display}).",
            "reason": reason,
            "legal_cards": [item.code for item in self.legal_options(led_suit)],
        }

    def analyze(self):
        """Возвращает краткую сводку по руке и неизвестным картам."""
        result = self.analyzer.summary()
        result["hand_names"] = [russian_card_name(code) for code in result["hand"]]
        result["unknown_count"] = len(result["unknown"])
        return result

    @staticmethod
    def winner(plays, led_suit):
        """Определяет номер/идентификатор победителя текущей взятки."""
        return trick_winner(plays, led_suit)

    @staticmethod
    def winner_text(plays, led_suit):
        """Формирует русское описание карты, выигравшей взятку."""
        winner_id = trick_winner(plays, led_suit)
        winning_card = next(card for player, card in plays if player == winner_id)
        card = Card(winning_card)
        return {
            "winner": winner_id,
            "card": card.code,
            "card_name": russian_card_name(card),
            "text": f"Взятку выигрывает игрок {winner_id}: {russian_card_name(card)} ({card.display}).",
        }


__all__ = ["AIBattleAssistant"]
