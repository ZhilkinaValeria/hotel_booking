"""
Вспомогательные функции для консольного интерфейса
"""
import os
from datetime import datetime

def clear_screen():
    """Очистка экрана консоли"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title: str):
    """Вывод заголовка"""
    print("=" * 50)
    print(f"{title:^50}")
    print("=" * 50)

def print_menu(options: list):
    """Вывод меню"""
    print_header("МЕНЮ")
    for i, option in enumerate(options, 1):
        print(f"{i}. {option}")
    print("-" * 50)

def get_choice(min_val: int, max_val: int) -> int:
    """Получение выбора пользователя"""
    while True:
        try:
            choice = int(input(f"Выберите опцию ({min_val}-{max_val}): "))
            if min_val <= choice <= max_val:
                return choice
            else:
                print(f"Пожалуйста, введите число от {min_val} до {max_val}")
        except ValueError:
            print("Пожалуйста, введите число")

def get_input(prompt: str, required: bool = True) -> str:
    """Получение ввода от пользователя"""
    while True:
        value = input(prompt).strip()
        if not value and required:
            print("Это поле обязательно для заполнения")
            continue
        return value

def format_date(date_str: str) -> str:
    """Форматирование даты"""
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        return date_obj.strftime("%d.%m.%Y")
    except ValueError:
        return date_str