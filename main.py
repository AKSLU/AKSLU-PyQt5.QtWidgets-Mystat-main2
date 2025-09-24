import sys
import warnings
from typing import Union
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QGridLayout, QPushButton, QStackedLayout,
    QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon
from core import MyStatInterface

warnings.filterwarnings("ignore", category=DeprecationWarning)


class UIBuilder:
    """
    Вспомогательный класс для создания карточек и блоков
    """

    @staticmethod
    def create_card(title: str, value: str, color: str) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(f"background-color: {color};")
        card.setFixedHeight(100)
        layout = QVBoxLayout()
        layout.setSpacing(2)

        label_value = QLabel(value)
        label_value.setFont(QFont("Segoe UI", 20, QFont.Bold))
        label_value.setAlignment(Qt.AlignCenter)

        label_title = QLabel(title)
        label_title.setFont(QFont("Segoe UI", 10))
        label_title.setAlignment(Qt.AlignCenter)

        layout.addWidget(label_value)
        layout.addWidget(label_title)
        card.setLayout(layout)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setOffset(0, 4)
        card.setGraphicsEffect(shadow)

        return card

    @staticmethod
    def create_block(title: str, content: str) -> QFrame:
        block = QFrame()
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 6, 8, 6)

        header = QLabel(title)
        header.setFont(QFont("Segoe UI", 10, QFont.Bold))
        header.setFixedHeight(20)

        body = QLabel(content)
        body.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        body.setWordWrap(True)
        body.setFont(QFont("Segoe UI", 9))

        layout.addWidget(header)
        layout.addWidget(body)
        block.setLayout(layout)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(5)
        shadow.setOffset(0, 3)
        block.setGraphicsEffect(shadow)

        return block


class MyStatApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MyStat")
        self.setGeometry(100, 100, 1200, 700)

        # Авторизация
        self.mystat = MyStatInterface("Utemb_aa50", "lookism20062007#A")

        if not self.mystat.token:
            print("Ошибка аутентификации")
        else:
            print("Токен получен")

        self.initUI()

    def initUI(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f2f5;
                font-family: 'Segoe UI', sans-serif;
            }

            #menuButton {
                background-color: transparent;
                border: none;
                color: #333;
            }

            #menuButton:hover {
                background-color: #dcdcdc;
                border-radius: 10px;
            }

            #card {
                border-radius: 10px;
                color: white;
            }

            QFrame {
                background-color: white;
                border-radius: 10px;
            }

            QLabel {
                color: #333;
            }
        """)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)

        # Боковое меню
        side_menu = QVBoxLayout()
        side_menu.setSpacing(15)
        side_menu.setAlignment(Qt.AlignTop)

        icons = ["home", "tasks", "calendar", "grades", "stats", "settings"]
        self.menu_buttons = {}

        for name in icons:
            btn = QPushButton(name.capitalize())
            btn.setObjectName("menuButton")
            btn.setIcon(QIcon(f"icons/{name}.png"))
            btn.setIconSize(QSize(24, 24))
            btn.setFixedHeight(50)
            btn.setStyleSheet("text-align: left; padding-left: 10px;")
            btn.clicked.connect(lambda _, n=name: self.switch_page(n))
            side_menu.addWidget(btn)
            self.menu_buttons[name] = btn

        side_menu_frame = QFrame()
        side_menu_frame.setLayout(side_menu)
        side_menu_frame.setFixedWidth(160)

        # Центральное содержимое
        self.content_stack = QStackedLayout()

        # Страницы
        self.pages = {
            "home": self.create_home_page(),
            "tasks": self.create_placeholder_page("Задания"),
            "calendar": self.create_placeholder_page("Календарь"),
            "grades": self.create_placeholder_page("Оценки"),
            "stats": self.create_placeholder_page("Статистика"),
            "settings": self.create_placeholder_page("Настройки")
        }

        for page in self.pages.values():
            self.content_stack.addWidget(page)

        content_wrapper = QWidget()
        content_wrapper.setLayout(self.content_stack)

        main_layout.addWidget(side_menu_frame)
        main_layout.addWidget(content_wrapper)

        self.setLayout(main_layout)
        self.switch_page("home")

    def switch_page(self, page_name):
        if page_name in self.pages:
            index = list(self.pages.keys()).index(page_name)
            self.content_stack.setCurrentIndex(index)

    def create_home_page(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Заголовок страницы
        title = QLabel("Главная")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        layout.addWidget(title)

        # Верхние карточки
        marks = self.mystat.get_marks()
        tasks_to_do = sum(1 for m in marks if m.get("mark") != "12") if marks else 0
        tasks_overdue = tasks_to_do // 2 if tasks_to_do else 0  # Заглушка

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)
        cards_layout.addWidget(UIBuilder.create_card("Задания к выполнению", str(tasks_to_do), "#6C63FF"))
        cards_layout.addWidget(UIBuilder.create_card("Задания просрочено", f"{tasks_overdue}/{tasks_to_do}", "#FF6B6B"))
        layout.addLayout(cards_layout)

        # Нижние блоки
        grid = QGridLayout()
        grid.setSpacing(15)

        avg_mark = self.calculate_average_mark(marks)
        grid.addWidget(UIBuilder.create_block("Средний балл", str(avg_mark)), 0, 0)

        marks_str = "\n".join(f"{m.get('mark_date')}: {m.get('mark')}" for m in marks[:10]) if marks else "Нет данных"
        grid.addWidget(UIBuilder.create_block("Оценки", marks_str), 1, 0)

        grid.addWidget(UIBuilder.create_block("Посещаемость", "100% посещение\n0% пропуск\n0% опоздание"), 1, 1)

        from datetime import date
        today = date.today().isoformat()
        schedule = self.mystat.get_schedule(today)
        schedule_str = self.format_schedule(schedule) if schedule else "Нет расписания"
        grid.addWidget(UIBuilder.create_block("Расписание", schedule_str), 0, 1)

        layout.addLayout(grid)
        widget.setLayout(layout)
        return widget

    def create_placeholder_page(self, title):
        widget = QWidget()
        layout = QVBoxLayout()
        label = QLabel(f"{title} (в разработке)")
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont("Segoe UI", 18))
        layout.addWidget(label)
        widget.setLayout(layout)
        return widget

    def calculate_average_mark(self, marks) -> Union[str, float]:
        if not marks:
            return "—"
        total = 0
        count = 0
        for m in marks:
            try:
                total += int(m.get("mark", 0))
                count += 1
            except ValueError:
                continue
        return round(total / count, 2) if count > 0 else "—"

    def format_schedule(self, schedule: dict) -> str:
        days = []
        for day in schedule:
            lessons = schedule[day]
            if not lessons:
                days.append(f"{day}: Нет уроков")
                continue
            line = f"{day}: " + ", ".join(l.get("lesson", "Урок") for l in lessons if isinstance(l, dict))
            days.append(line)
        return "\n".join(days)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyStatApp()
    window.show()
    sys.exit(app.exec_())


