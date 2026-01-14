"""
Главный файл приложения - система бронирования отеля
"""
from datetime import datetime
from database import Database
from services import BookingService
from utils import clear_screen, print_header, print_menu, get_choice, get_input, format_date


def init_sample_data(db: Database):
    """Инициализация тестовых данных"""
    # Создаем тестовые номера, если их нет
    rooms = db.get_all_rooms()
    if not rooms:
        sample_rooms = [
            {
                "room_id": 1,
                "room_number": "101",
                "room_type": "standard",
                "price_per_night": 2500.00,
                "capacity": 2,
                "status": "available"
            },
            {
                "room_id": 2,
                "room_number": "102",
                "room_type": "standard",
                "price_per_night": 2500.00,
                "capacity": 2,
                "status": "available"
            },
            {
                "room_id": 3,
                "room_number": "201",
                "room_type": "luxury",
                "price_per_night": 5000.00,
                "capacity": 3,
                "status": "available"
            },
            {
                "room_id": 4,
                "room_number": "202",
                "room_type": "suite",
                "price_per_night": 8000.00,
                "capacity": 4,
                "status": "available"
            }
        ]

        db._save_data(db.rooms_file, sample_rooms)
        print("Тестовые номера созданы")


def guest_registration(service: BookingService):
    """Регистрация нового гостя"""
    clear_screen()
    print_header("РЕГИСТРАЦИЯ ГОСТЯ")

    print("Пожалуйста, заполните данные:")
    first_name = get_input("Имя: ")
    last_name = get_input("Фамилия: ")
    email = get_input("Email: ")
    phone = get_input("Телефон: ")
    passport = get_input("Номер паспорта: ")

    guest = service.register_guest(first_name, last_name, email, phone, passport)

    print(f"\n✓ Гость успешно зарегистрирован!")
    print(f"ID гостя: {guest.guest_id}")
    print(f"ФИО: {guest.full_name()}")
    print(f"Email: {guest.email}")

    input("\nНажмите Enter для продолжения...")
    return guest


def search_and_book_room(service: BookingService, guest_id: int):
    """Поиск и бронирование номера"""
    clear_screen()
    print_header("ПОИСК И БРОНИРОВАНИЕ НОМЕРА")

    # Запрос параметров поиска
    print("Выберите тип номера:")
    print("1. Стандарт (2 человека)")
    print("2. Люкс (3 человека)")
    print("3. Сьют (4 человека)")
    print("4. Любой тип")

    choice = get_choice(1, 4)
    room_type_map = {
        1: "standard",
        2: "luxury",
        3: "suite",
        4: None
    }
    room_type = room_type_map[choice]

    check_in = get_input("Дата заезда (ГГГГ-ММ-ДД): ")
    check_out = get_input("Дата выезда (ГГГГ-ММ-ДД): ")

    # Поиск доступных номеров
    rooms = service.find_available_rooms(check_in, check_out, room_type)

    if not rooms:
        print("\n❌ Нет доступных номеров по вашим критериям")
        input("\nНажмите Enter для продолжения...")
        return

    # Вывод доступных номеров
    print(f"\nДоступные номера ({len(rooms)}):")
    print("-" * 70)
    print(f"{'№':<3} {'Номер':<8} {'Тип':<12} {'Вместимость':<12} {'Цена/ночь':<12} {'Статус':<15}")
    print("-" * 70)

    for i, room in enumerate(rooms, 1):
        print(f"{i:<3} {room.room_number:<8} {room.room_type:<12} "
              f"{room.capacity:<12} {room.price_per_night:<12.2f} "
              f"{room.get_status_text():<15}")

    # Выбор номера
    print("\n" + "-" * 70)
    choice = get_choice(1, len(rooms))
    selected_room = rooms[choice - 1]

    # Подтверждение бронирования
    print(f"\nВыбран номер: {selected_room.room_number}")
    print(f"Тип: {selected_room.room_type}")
    print(f"Цена за ночь: {selected_room.price_per_night:.2f} руб.")
    print(f"Даты: {format_date(check_in)} - {format_date(check_out)}")

    confirm = get_input("\nПодтвердить бронирование? (да/нет): ").lower()
    if confirm == 'да':
        success, message, booking = service.create_booking(
            guest_id, selected_room.room_id, check_in, check_out
        )

        if success:
            print(f"\n✓ {message}")
            print(f"Номер бронирования: {booking.booking_id}")
            print(f"Сумма: {booking.total_amount:.2f} руб.")
            print(f"Статус: {booking.status}")
        else:
            print(f"\n❌ {message}")
    else:
        print("\nБронирование отменено")

    input("\nНажмите Enter для продолжения...")


def view_guest_bookings(service: BookingService, guest_id: int):
    """Просмотр бронирований гостя"""
    clear_screen()
    print_header("МОИ БРОНИРОВАНИЯ")

    bookings = service.get_guest_bookings(guest_id)

    if not bookings:
        print("У вас нет активных бронирований")
        input("\nНажмите Enter для продолжения...")
        return

    print(f"Найдено бронирований: {len(bookings)}")
    print("-" * 90)
    print(f"{'ID':<5} {'Номер':<8} {'Даты':<25} {'Сумма':<12} {'Статус':<15} {'Создано':<20}")
    print("-" * 90)

    for booking in bookings:
        dates = f"{format_date(booking.check_in_date)} - {format_date(booking.check_out_date)}"
        print(f"{booking.booking_id:<5} {booking.room_id:<8} {dates:<25} "
              f"{booking.total_amount:<12.2f} {booking.status:<15} {booking.created_at:<20}")

    # Опция отмены бронирования
    print("\n1. Вернуться в меню")
    print("2. Отменить бронирование")

    choice = get_choice(1, 2)

    if choice == 2:
        booking_id = int(get_input("Введите ID бронирования для отмены: "))
        success, message = service.cancel_booking(booking_id)
        print(f"\n{'✓' if success else '❌'} {message}")

    input("\nНажмите Enter для продолжения...")


def view_all_rooms(db: Database):
    """Просмотр всех номеров отеля"""
    clear_screen()
    print_header("ВСЕ НОМЕРА ОТЕЛЯ")

    rooms = db.get_all_rooms()

    print(f"Всего номеров: {len(rooms)}")
    print("-" * 80)
    print(f"{'ID':<3} {'Номер':<8} {'Тип':<12} {'Вместимость':<12} {'Цена/ночь':<12} {'Статус':<15}")
    print("-" * 80)

    for room in rooms:
        print(f"{room.room_id:<3} {room.room_number:<8} {room.room_type:<12} "
              f"{room.capacity:<12} {room.price_per_night:<12.2f} "
              f"{room.get_status_text():<15}")

    input("\nНажмите Enter для продолжения...")


def main():
    """Главная функция приложения"""
    # Инициализация
    db = Database()
    service = BookingService(db)

    # Создание тестовых данных
    init_sample_data(db)

    # Текущий гость (для упрощения - последний зарегистрированный)
    current_guest = None

    while True:
        clear_screen()
        print_header("СИСТЕМА БРОНИРОВАНИЯ ОТЕЛЯ 'ГРАНД ПЛАЗА'")

        if current_guest:
            print(f"Текущий гость: {current_guest.full_name()} (ID: {current_guest.guest_id})")
        else:
            print("Гость не авторизован")

        print_menu([
            "Регистрация нового гостя",
            "Поиск и бронирование номера",
            "Мои бронирования",
            "Просмотр всех номеров",
            "Выход"
        ])

        choice = get_choice(1, 5)

        if choice == 1:
            current_guest = guest_registration(service)
        elif choice == 2:
            if not current_guest:
                print("\n❌ Сначала зарегистрируйтесь как гость")
                input("Нажмите Enter для продолжения...")
            else:
                search_and_book_room(service, current_guest.guest_id)
        elif choice == 3:
            if not current_guest:
                print("\n❌ Сначала зарегистрируйтесь как гость")
                input("Нажмите Enter для продолжения...")
            else:
                view_guest_bookings(service, current_guest.guest_id)
        elif choice == 4:
            view_all_rooms(db)
        elif choice == 5:
            print("\nСпасибо за использование системы бронирования!")
            break


if __name__ == "__main__":
    main()