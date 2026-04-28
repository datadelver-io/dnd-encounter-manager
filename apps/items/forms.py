from django import forms
from .models import Item, WeaponDetail, ArmorDetail, ItemType


class ItemForm(forms.ModelForm):
    item_type = forms.TypedChoiceField(
        choices=ItemType.choices,
        coerce=str,
        initial=ItemType.WEAPON,
    )

    class Meta:
        model = Item
        fields = ['name', 'description', 'item_type', 'weight', 'value_gp']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class WeaponDetailForm(forms.ModelForm):
    damage_dice = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 1d8'}),
    )
    damage_type = forms.ChoiceField(
        choices=[('', '---------')] + list(WeaponDetail._meta.get_field('damage_type').choices or []),
        required=False,
    )

    class Meta:
        model = WeaponDetail
        fields = ['damage_dice', 'damage_type']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import DamageType
        self.fields['damage_type'].choices = [('', '---------')] + list(DamageType.choices)


class ArmorDetailForm(forms.ModelForm):
    ac_bonus = forms.IntegerField(required=False, min_value=0)
    armor_type = forms.ChoiceField(required=False)

    class Meta:
        model = ArmorDetail
        fields = ['ac_bonus', 'armor_type']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import ArmorType
        self.fields['armor_type'].choices = [('', '---------')] + list(ArmorType.choices)
