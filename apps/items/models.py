from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ItemType(models.TextChoices):
    WEAPON = 'weapon', 'Weapon'
    ARMOR = 'armor', 'Armor'
    CONSUMABLE = 'consumable', 'Consumable'
    MISC = 'misc', 'Miscellaneous'


class DamageType(models.TextChoices):
    SLASHING = 'slashing', 'Slashing'
    PIERCING = 'piercing', 'Piercing'
    BLUDGEONING = 'bludgeoning', 'Bludgeoning'
    FIRE = 'fire', 'Fire'
    COLD = 'cold', 'Cold'
    LIGHTNING = 'lightning', 'Lightning'
    POISON = 'poison', 'Poison'
    ACID = 'acid', 'Acid'
    NECROTIC = 'necrotic', 'Necrotic'
    RADIANT = 'radiant', 'Radiant'
    PSYCHIC = 'psychic', 'Psychic'
    THUNDER = 'thunder', 'Thunder'
    FORCE = 'force', 'Force'


class ArmorType(models.TextChoices):
    LIGHT = 'light', 'Light'
    MEDIUM = 'medium', 'Medium'
    HEAVY = 'heavy', 'Heavy'
    SHIELD = 'shield', 'Shield'


class Item(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    weight = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    value_gp = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    item_type = models.CharField(max_length=20, choices=ItemType)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = [('owner', 'name')]

    def __str__(self):
        return self.name


class WeaponDetail(models.Model):
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='weapon_detail')
    damage_dice = models.CharField(max_length=20)
    damage_type = models.CharField(max_length=20, choices=DamageType)

    def __str__(self):
        return f"{self.item.name} ({self.damage_dice} {self.damage_type})"


class ArmorDetail(models.Model):
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='armor_detail')
    ac_bonus = models.PositiveSmallIntegerField()
    armor_type = models.CharField(max_length=20, choices=ArmorType)

    def __str__(self):
        return f"{self.item.name} (AC +{self.ac_bonus})"
