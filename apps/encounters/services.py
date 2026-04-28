from .models import Encounter, EncounterStatus


def start_encounter(encounter: Encounter) -> None:
    combatants = list(encounter.combatants.filter(is_active=True))
    combatants.sort(key=lambda c: (-(c.initiative or 0), c.character.name))
    for i, c in enumerate(combatants):
        c.turn_order = i
        c.is_current_turn = (i == 0)
        c.save(update_fields=['turn_order', 'is_current_turn'])
    encounter.status = EncounterStatus.ACTIVE
    encounter.current_round = 1
    encounter.save(update_fields=['status', 'current_round'])


def advance_turn(encounter: Encounter) -> None:
    active = list(encounter.combatants.filter(is_active=True).order_by('turn_order'))
    if not active:
        return
    current_index = next((i for i, c in enumerate(active) if c.is_current_turn), None)
    if current_index is None:
        current_index = -1
    old = active[current_index] if current_index >= 0 else None
    next_index = (current_index + 1) % len(active)
    if next_index == 0:
        encounter.current_round += 1
        encounter.save(update_fields=['current_round'])
    if old:
        old.is_current_turn = False
        old.save(update_fields=['is_current_turn'])
    active[next_index].is_current_turn = True
    active[next_index].save(update_fields=['is_current_turn'])


def update_hp(combatant, delta: int, is_absolute: bool = False) -> None:
    if is_absolute:
        new_hp = delta
    else:
        new_hp = combatant.hp_current + delta
    combatant.hp_current = max(0, min(combatant.hp_max, new_hp))
    combatant.save(update_fields=['hp_current'])
