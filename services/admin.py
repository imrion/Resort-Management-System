from django.contrib import admin
from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('service_name', 'price', 'availability')
    list_filter = ('availability',)
    search_fields = ('service_name',)
