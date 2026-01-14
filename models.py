"""
Модели данных для системы бронирования отеля
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class Guest:
    """Модель гостя"""
    guest_id: int
    first_name: str
    last_name: str
    email: str
    phone: str
    passport_number: str
    created_at: str

    def to_dict(self):
        """Конвертирует объект в словарь"""
        return asdict(self)

    def full_name(self):
        """Полное имя гостя"""
        return f"{self.last_name} {self.first_name}"

@dataclass
class Room:
    """Модель номера отеля"""
    room_id: int
    room_number: str
    room_type: str  # "standard", "luxury", "suite"
    price_per_night: float
    capacity: int
    status: str  # "available", "occupied", "maintenance"

    def to_dict(self):
        return asdict(self)

    def get_status_text(self):
        """Текстовое представление статуса"""
        status_map = {
            "available": "Свободен",
            "occupied": "Занят",
            "maintenance": "На обслуживании"
        }
        return status_map.get(self.status, self.status)

@dataclass
class Booking:
    """Модель бронирования"""
    booking_id: int
    guest_id: int
    room_id: int
    check_in_date: str
    check_out_date: str
    status: str  # "confirmed", "cancelled", "completed"
    total_amount: float
    created_at: str

    def to_dict(self):
        return asdict(self)