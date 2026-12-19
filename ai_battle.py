"""Связующий модуль игрового помощника Tatarin-AI.

Объединяет правила допустимого хода, базовую стратегию, анализ известных
карт и русское отображение. Не получает доступ к закрытым картам соперников.
"""

from cards import Card, parse_card, parse_cards, RANK_NAMES
from game_analyzer import GameAnalyzer
from strategy import legal_cards, recommend_move, trick_winner


SUIT_NAME_FOR_CARD = {
    "C": "треф",
    "S": "пик",
    "H": "червей",
    "D": "бубен",
}


def russian_card_name(value):
    """Возвращает короткое русское название карты с мастью."""
    card = parse_card(value)
    return f"{RANK_NAMES[card.rank]} {SUIT_NAME_FOR_CARD[card.suit]}"


class AIBattleAssistant:
    """Помощник для анализа руки и текущей взятки."""

    def __init__(self, hand, played=None, deck_size=32, opponent_hand_size=8):
        # Приводим карты к единому формату и проверяем повторы.
        self.hand = parse_cards(hand)
        self.played = [parse_card(card) for card in (played or [])]

        # Используем фактические имена параметров GameAnalyzer из game_analyzer.py.
        self.analyzer = GameAnalyzer(
            [card.code for card in self.hand],
            [card.code for card in self.played],
            deck_size=deck_size,
            opponent_hand_size=opponent_hand_size,
        )

    def legal_options(self, led_suit=None):
        """Возвращает допустимые карты в виде объектов Card."""
        codes = legal_cards([card.code for card in self.hand], led_suit=led_suit)
        return [Card(code) for code in codes]

    def recommend(self, led_suit=None, partner_winning=False):
        """Возвращает карту-подсказку и объяснение на русском языке."""
        result = recommend_move(
            [card.code for card in self.hand],
            led_suit=led_suit,
            partner_winning=partner_winning,
        )
        card = Card(result["card"])
        return {
            "card": card.code,
            "card_name": russian_card_name(card),
            "display": card.display,
            "text": f"Рекомендуется сыграть: {russian_card_name(card)} ({card.display}).",
            "reason": result["reason"],
            "legal_cards": [item.code for item in self.legal_options(led_suit)],
        }

    def analyze(self):
        """Формирует сводку через метод summary() анализатора."""
        result = self.analyzer.summary()
        unknown = list(result["unknown"])
        hand_codes = [card.code for card in self.hand]
        return {
            "hand": hand_codes,
            "hand_names": [russian_card_name(code) for code in hand_codes],
            "played": [card.code for card in self.played],
            "unknown": unknown,
            "unknown_count": len(unknown),
            "opponent_cards_assumed": self.analyzer.opponent_hand_size,
            "jack_probability": result["probability_any_jack"],
            "hand_points": result["hand_points"],
            "text": (
                f"Неизвестных карт: {len(unknown)}. "
                f"Очков в руке: {result['hand_points']}. "
                f"Вероятность хотя бы одного неизвестного валета "
                f"в условной руке соперника: {result['probability_any_jack']:.1%}."
            ),
        }

    @staticmethod
    def winner(plays, led_suit):
        """Возвращает идентификатор игрока, выигравшего взятку."""
        return trick_winner(plays, led_suit)

    @staticmethod
    def winner_text(plays, led_suit):
        """Возвращает русское описание победителя и его карты."""
        winner_id = trick_winner(plays, led_suit)
        winning_card = next(card for player, card in plays if player == winner_id)
        card = Card(winning_card)
        return {
            "winner": winner_id,
            "card": card.code,
            "card_name": russian_card_name(card),
            "text": f"Взятку выигрывает игрок {winner_id}: {russian_card_name(card)} ({card.display}).",
        }


__all__ = ["AIBattleAssistant", "russian_card_name"]
