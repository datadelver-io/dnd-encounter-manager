from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.items.models import Item, WeaponDetail, ArmorDetail

User = get_user_model()

WEAPONS = [
    {'name': 'Longsword', 'description': 'A versatile one-handed sword.', 'weight': '3.00', 'value_gp': '15.00', 'damage_dice': '1d8', 'damage_type': 'slashing'},
    {'name': 'Shortsword', 'description': 'A light finesse blade.', 'weight': '2.00', 'value_gp': '10.00', 'damage_dice': '1d6', 'damage_type': 'piercing'},
    {'name': 'Greataxe', 'description': 'A massive two-handed axe.', 'weight': '7.00', 'value_gp': '30.00', 'damage_dice': '1d12', 'damage_type': 'slashing'},
    {'name': 'Dagger', 'description': 'A small blade, throwable.', 'weight': '1.00', 'value_gp': '2.00', 'damage_dice': '1d4', 'damage_type': 'piercing'},
    {'name': 'Handaxe', 'description': 'A light thrown axe.', 'weight': '2.00', 'value_gp': '5.00', 'damage_dice': '1d6', 'damage_type': 'slashing'},
    {'name': 'Quarterstaff', 'description': 'A wooden staff, versatile.', 'weight': '4.00', 'value_gp': '0.20', 'damage_dice': '1d6', 'damage_type': 'bludgeoning'},
    {'name': 'Rapier', 'description': 'An elegant finesse sword.', 'weight': '2.00', 'value_gp': '25.00', 'damage_dice': '1d8', 'damage_type': 'piercing'},
    {'name': 'Warhammer', 'description': 'A heavy bludgeoning weapon.', 'weight': '5.00', 'value_gp': '15.00', 'damage_dice': '1d8', 'damage_type': 'bludgeoning'},
]

ARMORS = [
    {'name': 'Leather Armor', 'description': 'Light armor made from tanned leather.', 'weight': '10.00', 'value_gp': '10.00', 'ac_bonus': 11, 'armor_type': 'light'},
    {'name': 'Chain Mail', 'description': 'Interlocking metal rings.', 'weight': '55.00', 'value_gp': '75.00', 'ac_bonus': 16, 'armor_type': 'heavy'},
    {'name': 'Studded Leather', 'description': 'Leather reinforced with rivets.', 'weight': '13.00', 'value_gp': '45.00', 'ac_bonus': 12, 'armor_type': 'light'},
    {'name': 'Scale Mail', 'description': 'Overlapping metal scales.', 'weight': '45.00', 'value_gp': '50.00', 'ac_bonus': 14, 'armor_type': 'medium'},
    {'name': 'Shield', 'description': 'A wooden or metal shield (+2 AC).', 'weight': '6.00', 'value_gp': '10.00', 'ac_bonus': 2, 'armor_type': 'shield'},
    {'name': 'Plate Armor', 'description': 'Full plate of fitted metal.', 'weight': '65.00', 'value_gp': '1500.00', 'ac_bonus': 18, 'armor_type': 'heavy'},
]

CONSUMABLES = [
    {'name': 'Healing Potion', 'description': 'Restores 2d4+2 hit points when consumed.', 'weight': '0.50', 'value_gp': '50.00'},
    {'name': 'Greater Healing Potion', 'description': 'Restores 4d4+4 hit points when consumed.', 'weight': '0.50', 'value_gp': '150.00'},
    {'name': 'Antitoxin', 'description': 'Grants advantage on Constitution saves vs poison for 1 hour.', 'weight': '0.00', 'value_gp': '50.00'},
]

MISC = [
    {'name': 'Rope (50 ft)', 'description': 'Hempen rope, 50 feet.', 'weight': '10.00', 'value_gp': '1.00'},
    {'name': 'Torch', 'description': 'Burns for 1 hour, 20-foot radius bright light.', 'weight': '1.00', 'value_gp': '0.01'},
    {'name': 'Thieves\' Tools', 'description': 'Used to pick locks and disarm traps.', 'weight': '1.00', 'value_gp': '25.00'},
]


class Command(BaseCommand):
    help = 'Seeds the database with starter items for a given user'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username to assign items to')

    def handle(self, *args, **options):
        username = options['username']
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            self.stderr.write(f'User "{username}" not found.')
            return

        created = 0

        for data in WEAPONS:
            item, new = Item.objects.get_or_create(
                owner=user, name=data['name'],
                defaults={
                    'description': data['description'],
                    'weight': data['weight'],
                    'value_gp': data['value_gp'],
                    'item_type': 'weapon',
                }
            )
            if new:
                WeaponDetail.objects.create(item=item, damage_dice=data['damage_dice'], damage_type=data['damage_type'])
                created += 1

        for data in ARMORS:
            item, new = Item.objects.get_or_create(
                owner=user, name=data['name'],
                defaults={
                    'description': data['description'],
                    'weight': data['weight'],
                    'value_gp': data['value_gp'],
                    'item_type': 'armor',
                }
            )
            if new:
                ArmorDetail.objects.create(item=item, ac_bonus=data['ac_bonus'], armor_type=data['armor_type'])
                created += 1

        for data in CONSUMABLES:
            _, new = Item.objects.get_or_create(
                owner=user, name=data['name'],
                defaults={
                    'description': data['description'],
                    'weight': data['weight'],
                    'value_gp': data['value_gp'],
                    'item_type': 'consumable',
                }
            )
            if new:
                created += 1

        for data in MISC:
            _, new = Item.objects.get_or_create(
                owner=user, name=data['name'],
                defaults={
                    'description': data['description'],
                    'weight': data['weight'],
                    'value_gp': data['value_gp'],
                    'item_type': 'misc',
                }
            )
            if new:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Seeded {created} items for user "{username}".'))
