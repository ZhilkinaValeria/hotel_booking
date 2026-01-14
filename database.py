"""
Работа с файловой базой данных (JSON)
"""
import json
import os
from typing import Optional, List, Dict
from models import Guest, Room, Booking

class Database:
    """Класс для работы с файловой БД"""

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.guests_file = os.path.join(data_dir, "guests.json")  # Исправлено: было guents_file
        self.rooms_file = os.path.join(data_dir, "rooms.json")
        self.bookings_file = os.path.join(data_dir, "bookings.json")

        # Создаем папку для данных, если ее нет
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        # Инициализируем файлы, если они не существуют
        self._init_files()

    def _init_files(self):
        """Инициализация файлов БД"""
        for file_path in [self.guests_file, self.rooms_file, self.bookings_file]:
            if not os.path.exists(file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)

    def _load_data(self, file_path: str) -> List[Dict]:
        """Загрузка данных из JSON файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_data(self, file_path: str, data: List[Dict]):
        """Сохранение данных в JSON файл"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    # Методы для работы с гостями
    def get_all_guests(self) -> List[Guest]:
        """Получить всех гостей"""
        data = self._load_data(self.guests_file)
        return [Guest(**item) for item in data]

    def add_guest(self, guest: Guest) -> int:
        """Добавить нового гостя"""
        guests = self.get_all_guests()
        # Генерируем новый ID
        if guests:
            guest_id = max([g.guest_id for g in guests]) + 1
        else:
            guest_id = 1
        guest.guest_id = guest_id
        guests.append(guest)

        # Сохраняем
        self._save_data(self.guests_file, [g.to_dict() for g in guests])
        return guest_id

    def find_guest_by_email(self, email: str) -> Optional[Guest]:
        """Найти гостя по email"""
        guests = self.get_all_guests()
        for guest in guests:
            if guest.email.lower() == email.lower():
                return guest
        return None

    # Методы для работы с номерами
    def get_all_rooms(self) -> List[Room]:
        """Получить все номера"""
        data = self._load_data(self.rooms_file)
        return [Room(**item) for item in data]

    def get_available_rooms(self, room_type: Optional[str] = None) -> List[Room]:
        """Получить доступные номера"""
        rooms = self.get_all_rooms()
        available = [r for r in rooms if r.status == "available"]

        if room_type:
            available = [r for r in available if r.room_type == room_type]

        return available

    def get_room_by_id(self, room_id: int) -> Optional[Room]:
        """Найти номер по ID"""
        rooms = self.get_all_rooms()
        for room in rooms:
            if room.room_id == room_id:
                return room
        return None

    def update_room_status(self, room_id: int, status: str):
        """Обновить статус номера"""
        rooms = self.get_all_rooms()
        for room in rooms:
            if room.room_id == room_id:
                room.status = status
                break

        self._save_data(self.rooms_file, [r.to_dict() for r in rooms])

    # Методы для работы с бронированиями
    def get_all_bookings(self) -> List[Booking]:
        """Получить все бронирования"""
        data = self._load_data(self.bookings_file)
        return [Booking(**item) for item in data]

    def add_booking(self, booking: Booking) -> int:
        """Добавить новое бронирование"""
        bookings = self.get_all_bookings()
        # Генерируем новый ID
        if bookings:
            booking_id = max([b.booking_id for b in bookings]) + 1
        else:
            booking_id = 1
        booking.booking_id = booking_id
        bookings.append(booking)

        self._save_data(self.bookings_file, [b.to_dict() for b in bookings])
        return booking_id

    def get_bookings_by_guest(self, guest_id: int) -> List[Booking]:
        """Получить бронирования гостя"""
        bookings = self.get_all_bookings()
        return [b for b in bookings if b.guest_id == guest_id]