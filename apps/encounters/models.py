from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class EncounterStatus(models.TextChoices):
    PENDING = 'pending', 'Pending'
    ACTIVE = 'active', 'Active'
    COMPLETED = 'completed', 'Completed'


class Encounter(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='encounters')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=EncounterStatus, default=EncounterStatus.PENDING)
    current_round = models.PositiveSmallIntegerField(default=1)
    grid_cols = models.PositiveSmallIntegerField(default=20)
    grid_rows = models.PositiveSmallIntegerField(default=15)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def active_combatant(self):
        return self.combatants.filter(is_current_turn=True).first()


class Combatant(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.CASCADE, related_name='combatants')
    character = models.ForeignKey('characters.Character', on_delete=models.CASCADE)
    initiative = models.SmallIntegerField(null=True, blank=True)
    hp_current = models.PositiveSmallIntegerField()
    hp_max = models.PositiveSmallIntegerField()
    is_current_turn = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    turn_order = models.PositiveSmallIntegerField(null=True, blank=True)
    grid_x = models.SmallIntegerField(null=True, blank=True)
    grid_y = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        unique_together = [('encounter', 'character')]
        ordering = ['turn_order', '-initiative', 'character__name']

    def __str__(self):
        return f"{self.character.name} in {self.encounter.name}"

    @property
    def hp_percent(self):
        if self.hp_max == 0:
            return 0
        return max(0, min(100, int(self.hp_current / self.hp_max * 100)))
