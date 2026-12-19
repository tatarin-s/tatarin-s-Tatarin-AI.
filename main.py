"""
Главный русскоязычный интерфейс Tatarin-AI.
Работает на Kivy.
Если Kivy не установлен, модули ядра можно проверять отдельно.
"""

# ---------------------------------------------------------
# 1. Подключение интерфейса Kivy
# ---------------------------------------------------------

try:
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from kivy.uix.textinput import TextInput
    from kivy.uix.button import Button
    from kivy.uix.spinner import Spinner

    KIVY_AVAILABLE = True

except ImportError:
    KIVY_AVAILABLE = False


# ---------------------------------------------------------
# 2. Подключение игровых модулей
# ---------------------------------------------------------

from rules import classify_score

try:
    from game_analyzer import GameAnalyzer
    ANALYZER_AVAILABLE = True
except ImportError:
    GameAnalyzer = None
    ANALYZER_AVAILABLE = False


# ---------------------------------------------------------
# 3. Главный экран приложения
# ---------------------------------------------------------

if KIVY_AVAILABLE:

    class TatarinRoot(BoxLayout):
        """Главный экран Tatarin-AI."""

        def __init__(self, **kwargs):

            super().__init__(
                orientation="vertical",
                padding=16,
                spacing=10,
                **kwargs
            )

            # Заголовок приложения
            self.add_widget(
                Label(
                    text="Tatarin-AI — помощник по игре «Белка»",
                    size_hint_y=None,
                    height=55
                )
            )

            # Ввод очков команды A
            self.a = TextInput(
                hint_text="Очки команды A",
                multiline=False,
                input_filter="int"
            )

            # Ввод очков команды B
            self.b = TextInput(
                hint_text="Очки команды B",
                multiline=False,
                input_filter="int"
            )

            # Выбор начисления за яйца
            self.eggs = Spinner(
                text="Яйца: 2 глаза",
                values=("Яйца: 2 глаза", "Яйца: 4 глаза"),
                size_hint_y=None,
                height=48
            )

            # Ввод карт игрока
            self.hand = TextInput(
                hint_text="Ваши карты: CA, S10, HJ, D7",
                multiline=False,
                size_hint_y=None,
                height=48
            )

            # Уже сыгранные карты
            self.played = TextInput(
                hint_text="Сыгранные карты через запятую",
                multiline=False,
                size_hint_y=None,
                height=48
            )

            # Поле результатов
            self.result = Label(
                text="Введите очки команд или карты для анализа.",
                halign="left",
                valign="top"
            )

            self.result.bind(
                size=lambda instance, value:
                setattr(instance, "text_size", value)
            )

            # Кнопки управления
            score_button = Button(
                text="Проверить результат раздачи",
                size_hint_y=None,
                height=52,
                on_press=self.calculate
            )

            analyze_button = Button(
                text="Анализ моих карт",
                size_hint_y=None,
                height=52,
                on_press=self.analyze_cards
            )

            # Размещение элементов
            self.add_widget(self.a)
            self.add_widget(self.b)
            self.add_widget(self.eggs)
            self.add_widget(score_button)
            self.add_widget(self.hand)
            self.add_widget(self.played)
            self.add_widget(analyze_button)
            self.add_widget(self.result)

        # -------------------------------------------------
        # 4. Проверка результата раздачи
        # -------------------------------------------------

        def calculate(self, *_):

            try:
                a = int(self.a.text)
                b = int(self.b.text)

                award = (
                    4 if self.eggs.text.endswith("4 глаза")
                    else 2
                )

                data = classify_score(
                    a,
                    b,
                    eggs_award=award
                )

                winner = (
                    "Ничья"
                    if data["winner"] is None
                    else f"Команда {data['winner']}"
                )

                self.result.text = (
                    f"Результат: {data['result']}\n"
                    f"Победитель: {winner}\n"
                    f"Очки партии: {data['party_points']}"
                )

            except (ValueError, TypeError, KeyError) as error:

                self.result.text = (
                    f"Ошибка проверки результата: {error}"
                )

        # -------------------------------------------------
        # 5. Анализ карт игрока
        # -------------------------------------------------

        def analyze_cards(self, *_):

            if not ANALYZER_AVAILABLE:
                self.result.text = (
                    "Игровой анализатор недоступен.\n"
                    "Проверьте наличие game_analyzer.py."
                )
                return

            try:

                # Разделяем введённые карты по запятым
                hand = [
                    card.strip().upper()
                    for card in self.hand.text.split(",")
                    if card.strip()
                ]

                played = [
                    card.strip().upper()
                    for card in self.played.text.split(",")
                    if card.strip()
                ]

                if not hand:
                    self.result.text = (
                        "Сначала введите свои карты."
                    )
                    return

                # Создаём игровой анализатор
                analyzer = GameAnalyzer(
                    hand,
                    played=played or None,
                    deck_size=32,
                    opponent_hand_size=8
                )

                # Получаем сводку анализа
                data = analyzer.summary()

                # Выводим основные показатели
                self.result.text = (
                    "АНАЛИЗ TATARIN-AI\n\n"
                    f"Ваши карты: {data['hand']}\n"
                    f"Сыграно карт: {data['played']}\n"
                    f"Неизвестных карт: {len(data['unknown'])}\n"
                    f"Очки руки: {data['hand_points']}\n"
                    f"Вероятность наличия валета: "
                    f"{data['probability_any_jack']}\n\n"
                    "Анализ завершён."
                )

            except (ValueError, TypeError, KeyError) as error:

                self.result.text = (
                    f"Ошибка анализа карт: {error}"
                )


    # -----------------------------------------------------
    # 6. Запуск приложения
    # -----------------------------------------------------

    class TatarinAIApp(App):
        """Главное приложение Tatarin-AI."""

        def build(self):
            return TatarinRoot()


# ---------------------------------------------------------
# 7. Точка входа
# ---------------------------------------------------------

if __name__ == "__main__":

    if not KIVY_AVAILABLE:

        raise SystemExit(
            "Для запуска интерфейса установите Kivy. "
            "Игровое ядро можно проверять отдельно."
        )

    TatarinAIApp().run()
