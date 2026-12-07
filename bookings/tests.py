from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.db.models.deletion import ProtectedError

from foods.models import Food
from rooms.models import Room
from .models import Booking, BookingFood


class BookingModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='guest', password='pass')
        self.room = Room.objects.create(room_number='101', room_type='single', price_per_night=Decimal('80.00'), capacity=1)

    def make_booking(self, check_in=date(2026, 12, 10), check_out=date(2026, 12, 12)):
        return Booking.objects.create(user=self.user, room=self.room, check_in=check_in, check_out=check_out)

    def test_checkout_must_follow_checkin(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.make_booking(check_in=date(2026, 12, 10), check_out=date(2026, 12, 10))

    def test_food_price_is_snapshotted(self):
        booking = self.make_booking()
        food = Food.objects.create(food_name='Lunch', price=Decimal('12.50'))
        booking_food = BookingFood.objects.create(booking=booking, food=food)
        self.assertEqual(booking_food.unit_price, Decimal('12.50'))
        food.price = Decimal('15.00')
        food.save()
        booking_food.refresh_from_db()
        self.assertEqual(booking_food.unit_price, Decimal('12.50'))

    def test_nights(self):
        self.assertEqual(self.make_booking().nights, 2)

    def test_room_with_booking_cannot_be_deleted(self):
        self.make_booking()
        with self.assertRaises(ProtectedError):
            self.room.delete()
