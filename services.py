"""
Бизнес-логика системы бронирования
"""
from datetime import datetime
from typing import Optional, List, Tuple
from models import Guest, Room, Booking
from database import Database


class BookingService:
    """Сервис для работы с бронированиями"""

    def __init__(self, db: Database):
        self.db = db

    def register_guest(self, first_name: str, last_name: str,
                       email: str, phone: str, passport: str) -> Guest:
        """Регистрация нового гостя"""
        # Проверяем, существует ли гость с таким email
        existing_guest = self.db.find_guest_by_email(email)
        if existing_guest:
            return existing_guest

        # Создаем нового гостя
        guest = Guest(
            guest_id=0,  # Будет сгенерирован в БД
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            passport_number=passport,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        guest_id = self.db.add_guest(guest)
        guest.guest_id = guest_id
        return guest

    def find_available_rooms(self, check_in: str, check_out: str,
                             room_type: str = None, capacity: int = None) -> List[Room]:
        """
        Поиск доступных номеров на указанные даты
        Упрощенная версия - проверяем только статус номера
        """
        # В реальной системе здесь была бы проверка дат
        rooms = self.db.get_available_rooms(room_type)

        if capacity:
            rooms = [r for r in rooms if r.capacity >= capacity]

        return rooms

    def create_booking(self, guest_id: int, room_id: int,
                       check_in: str, check_out: str) -> Tuple[bool, str, Optional[Booking]]:
        """
        Создание нового бронирования
        Возвращает: (успех, сообщение, бронирование)
        """
        # Проверяем доступность номера
        room = self.db.get_room_by_id(room_id)
        if not room or room.status != "available":
            return False, "Номер недоступен для бронирования", None

        # Расчет стоимости (упрощенный)
        # В реальной системе здесь был бы расчет по дням
        total_amount = room.price_per_night * 1  # Упрощение: бронируем на 1 ночь

        # Создаем бронирование
        booking = Booking(
            booking_id=0,
            guest_id=guest_id,
            room_id=room_id,
            check_in_date=check_in,
            check_out_date=check_out,
            status="confirmed",
            total_amount=total_amount,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        booking_id = self.db.add_booking(booking)
        booking.booking_id = booking_id

        # Обновляем статус номера
        self.db.update_room_status(room_id, "occupied")

        return True, "Бронирование успешно создано", booking

    def cancel_booking(self, booking_id: int) -> Tuple[bool, str]:
        """Отмена бронирования"""
        bookings = self.db.get_all_bookings()

        for booking in bookings:
            if booking.booking_id == booking_id:
                if booking.status == "cancelled":
                    return False, "Бронирование уже отменено"

                booking.status = "cancelled"
                # Освобождаем номер
                self.db.update_room_status(booking.room_id, "available")

                # Сохраняем изменения
                self.db._save_data(self.db.bookings_file, [b.to_dict() for b in bookings])
                return True, "Бронирование успешно отменено"

        return False, "Бронирование не найдено"

    def get_guest_bookings(self, guest_id: int) -> List[Booking]:
        """Получение бронирований гостя"""
        return self.db.get_bookings_by_guest(guest_id)