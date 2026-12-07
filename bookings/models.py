from django.conf import settings
from django.db import models


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'
        COMPLETED = 'completed', 'Completed'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='bookings')
    room = models.ForeignKey('rooms.Room', on_delete=models.PROTECT, related_name='bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [models.CheckConstraint(condition=models.Q(check_out__gt=models.F('check_in')), name='booking_checkout_after_checkin')]

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    def __str__(self):
        return f'Booking #{self.pk} - {self.user} / {self.room}'


class BookingFood(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='food_items')
    food = models.ForeignKey('foods.Food', on_delete=models.PROTECT, related_name='booking_items')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def save(self, *args, **kwargs):
        if self.pk is None and self.unit_price is None:
            self.unit_price = self.food.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.quantity} × {self.food} for booking #{self.booking_id}'


class BookingService(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='service_items')
    service = models.ForeignKey('services.Service', on_delete=models.PROTECT, related_name='booking_items')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def save(self, *args, **kwargs):
        if self.pk is None and self.unit_price is None:
            self.unit_price = self.service.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.quantity} × {self.service} for booking #{self.booking_id}'


class Payment(models.Model):
    class Status(models.TextChoices):
        UNPAID = 'unpaid', 'Unpaid'
        PAID = 'paid', 'Paid'

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_date = models.DateTimeField(null=True, blank=True)
    payment_status = models.CharField(max_length=6, choices=Status.choices, default=Status.UNPAID)

    def __str__(self):
        return f'Payment for booking #{self.booking_id}: {self.get_payment_status_display()}'
