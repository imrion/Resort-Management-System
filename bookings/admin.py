from django.contrib import admin
from .models import Booking, BookingFood, BookingService, Payment


class BookingFoodInline(admin.TabularInline):
    model = BookingFood
    extra = 0


class BookingServiceInline(admin.TabularInline):
    model = BookingService
    extra = 0


class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    max_num = 1


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'room', 'check_in', 'check_out', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'check_in', 'check_out')
    search_fields = ('user__username', 'user__email', 'room__room_number')
    inlines = (BookingFoodInline, BookingServiceInline, PaymentInline)


@admin.register(BookingFood)
class BookingFoodAdmin(admin.ModelAdmin):
    list_display = ('booking', 'food', 'quantity', 'unit_price')
    list_filter = ('food',)
    search_fields = ('booking__user__username', 'food__food_name')


@admin.register(BookingService)
class BookingServiceAdmin(admin.ModelAdmin):
    list_display = ('booking', 'service', 'quantity', 'unit_price')
    list_filter = ('service',)
    search_fields = ('booking__user__username', 'service__service_name')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'amount_paid', 'payment_date', 'payment_status')
    list_filter = ('payment_status', 'payment_date')
    search_fields = ('booking__user__username', 'booking__user__email')
