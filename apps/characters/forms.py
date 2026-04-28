from django import forms
from django.forms import inlineformset_factory
from .models import Character, InventoryItem


class CharacterForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = [
            'name', 'race', 'char_class', 'level', 'is_npc',
            'hp_max', 'hp_current', 'armor_class',
            'strength', 'dexterity', 'constitution',
            'intelligence', 'wisdom', 'charisma',
        ]
        widgets = {
            'strength': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
            'dexterity': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
            'constitution': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
            'intelligence': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
            'wisdom': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
            'charisma': forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'stat-input'}),
        }


InventoryFormSet = inlineformset_factory(
    Character,
    InventoryItem,
    fields=['item', 'quantity', 'notes'],
    extra=1,
    can_delete=True,
    widgets={
        'notes': forms.TextInput(attrs={'placeholder': 'Optional notes'}),
    }
)
