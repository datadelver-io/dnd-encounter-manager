from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

User = get_user_model()


class Race(models.TextChoices):
    HUMAN = 'human', 'Human'
    ELF = 'elf', 'Elf'
    DWARF = 'dwarf', 'Dwarf'
    HALFLING = 'halfling', 'Halfling'
    HALF_ORC = 'half_orc', 'Half-Orc'
    TIEFLING = 'tiefling', 'Tiefling'
    DRAGONBORN = 'dragonborn', 'Dragonborn'
    GNOME = 'gnome', 'Gnome'


class CharClass(models.TextChoices):
    BARBARIAN = 'barbarian', 'Barbarian'
    BARD = 'bard', 'Bard'
    CLERIC = 'cleric', 'Cleric'
    DRUID = 'druid', 'Druid'
    FIGHTER = 'fighter', 'Fighter'
    MONK = 'monk', 'Monk'
    PALADIN = 'paladin', 'Paladin'
    RANGER = 'ranger', 'Ranger'
    ROGUE = 'rogue', 'Rogue'
    SORCERER = 'sorcerer', 'Sorcerer'
    WARLOCK = 'warlock', 'Warlock'
    WIZARD = 'wizard', 'Wizard'


class EquipmentSlotChoice(models.TextChoices):
    HEAD = 'head', 'Head'
    CHEST = 'chest', 'Chest'
    LEGS = 'legs', 'Legs'
    FEET = 'feet', 'Feet'
    MAIN_HAND = 'main_hand', 'Main Hand'
    OFF_HAND = 'off_hand', 'Off Hand'
    RING_1 = 'ring_1', 'Ring 1'
    RING_2 = 'ring_2', 'Ring 2'
    AMULET = 'amulet', 'Amulet'


STAT_VALIDATORS = [MinValueValidator(1), MaxValueValidator(20)]


class Character(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='characters')
    name = models.CharField(max_length=120)
    race = models.CharField(max_length=20, choices=Race)
    char_class = models.CharField(max_length=20, choices=CharClass)
    level = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    hp_max = models.PositiveSmallIntegerField(default=10)
    hp_current = models.PositiveSmallIntegerField(default=10)
    armor_class = models.PositiveSmallIntegerField(default=10)
    is_npc = models.BooleanField(default=False)

    strength = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)
    dexterity = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)
    constitution = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)
    intelligence = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)
    wisdom = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)
    charisma = models.PositiveSmallIntegerField(default=10, validators=STAT_VALIDATORS)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} (Lvl {self.level} {self.get_race_display()} {self.get_char_class_display()})"

    def _modifier(self, value):
        return (value - 10) // 2

    @property
    def str_modifier(self):
        return self._modifier(self.strength)

    @property
    def dex_modifier(self):
        return self._modifier(self.dexterity)

    @property
    def con_modifier(self):
        return self._modifier(self.constitution)

    @property
    def int_modifier(self):
        return self._modifier(self.intelligence)

    @property
    def wis_modifier(self):
        return self._modifier(self.wisdom)

    @property
    def cha_modifier(self):
        return self._modifier(self.charisma)

    @property
    def hp_percent(self):
        if self.hp_max == 0:
            return 0
        return max(0, min(100, int(self.hp_current / self.hp_max * 100)))


class InventoryItem(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='inventory')
    item = models.ForeignKey('items.Item', on_delete=models.PROTECT)
    quantity = models.PositiveSmallIntegerField(default=1)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = [('character', 'item')]
        ordering = ['item__name']

    def __str__(self):
        return f"{self.quantity}x {self.item.name}"


class EquipmentSlot(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='equipment_slots')
    slot = models.CharField(max_length=20, choices=EquipmentSlotChoice)
    item = models.ForeignKey('items.Item', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = [('character', 'slot')]
        ordering = ['slot']

    def __str__(self):
        item_name = self.item.name if self.item else 'Empty'
        return f"{self.get_slot_display()}: {item_name}"


@receiver(post_save, sender=Character)
def create_equipment_slots(sender, instance, created, **kwargs):
    if created:
        for slot in EquipmentSlotChoice:
            EquipmentSlot.objects.create(character=instance, slot=slot.value)
