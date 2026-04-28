from django.contrib import admin
from .models import Character, InventoryItem, EquipmentSlot


class InventoryItemInline(admin.TabularInline):
    model = InventoryItem
    extra = 0


class EquipmentSlotInline(admin.TabularInline):
    model = EquipmentSlot
    extra = 0


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ['name', 'race', 'char_class', 'level', 'is_npc', 'owner']
    list_filter = ['race', 'char_class', 'is_npc', 'owner']
    search_fields = ['name']
    inlines = [InventoryItemInline, EquipmentSlotInline]
