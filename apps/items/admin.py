from django.contrib import admin
from .models import Item, WeaponDetail, ArmorDetail


class WeaponDetailInline(admin.StackedInline):
    model = WeaponDetail
    extra = 0


class ArmorDetailInline(admin.StackedInline):
    model = ArmorDetail
    extra = 0


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'item_type', 'weight', 'value_gp', 'owner']
    list_filter = ['item_type', 'owner']
    search_fields = ['name']
    inlines = [WeaponDetailInline, ArmorDetailInline]
