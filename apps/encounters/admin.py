from django.contrib import admin
from .models import Encounter, Combatant


class CombatantInline(admin.TabularInline):
    model = Combatant
    extra = 0


@admin.register(Encounter)
class EncounterAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'current_round', 'owner']
    list_filter = ['status', 'owner']
    search_fields = ['name']
    inlines = [CombatantInline]
