from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.http import JsonResponse
import json
from .models import Encounter, Combatant, EncounterStatus
from .forms import EncounterForm
from .services import start_encounter, advance_turn, update_hp
from apps.characters.models import Character


class EncounterListView(LoginRequiredMixin, ListView):
    template_name = 'encounters/encounter_list.html'
    context_object_name = 'encounters'
    paginate_by = 20

    def get_queryset(self):
        qs = Encounter.objects.filter(owner=self.request.user)
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuses'] = EncounterStatus.choices
        ctx['current_status'] = self.request.GET.get('status', '')
        return ctx


class EncounterDetailView(LoginRequiredMixin, DetailView):
    template_name = 'encounters/encounter_detail.html'
    context_object_name = 'encounter'

    def get_queryset(self):
        return Encounter.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        encounter = self.object
        ctx['combatants'] = encounter.combatants.select_related('character').all()
        ctx['available_characters'] = Character.objects.filter(owner=self.request.user).exclude(
            id__in=encounter.combatants.values_list('character_id', flat=True)
        )
        return ctx


class EncounterCreateView(LoginRequiredMixin, CreateView):
    template_name = 'encounters/encounter_form.html'
    form_class = EncounterForm

    def get_success_url(self):
        return reverse('encounters:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, f'"{form.instance.name}" created.')
        return super().form_valid(form)


class EncounterUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'encounters/encounter_form.html'
    form_class = EncounterForm

    def get_queryset(self):
        return Encounter.objects.filter(owner=self.request.user)

    def get_success_url(self):
        return reverse('encounters:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'"{form.instance.name}" updated.')
        return super().form_valid(form)


class EncounterDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'encounters/encounter_confirm_delete.html'
    success_url = reverse_lazy('encounters:list')
    context_object_name = 'encounter'

    def get_queryset(self):
        return Encounter.objects.filter(owner=self.request.user).exclude(status=EncounterStatus.ACTIVE)

    def form_valid(self, form):
        messages.success(self.request, f'"{self.object.name}" deleted.')
        return super().form_valid(form)


class EncounterStartView(LoginRequiredMixin, View):
    def post(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        if encounter.status != EncounterStatus.PENDING:
            messages.error(request, 'Encounter has already been started.')
            return redirect('encounters:detail', pk=pk)
        if not encounter.combatants.filter(is_active=True).exists():
            messages.error(request, 'Add combatants before starting.')
            return redirect('encounters:detail', pk=pk)
        start_encounter(encounter)
        messages.success(request, 'Encounter started!')
        return redirect('encounters:detail', pk=pk)


class NextTurnView(LoginRequiredMixin, View):
    def post(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user, status=EncounterStatus.ACTIVE)
        advance_turn(encounter)
        return redirect('encounters:detail', pk=pk)


class AddCombatantView(LoginRequiredMixin, View):
    def post(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        character_id = request.POST.get('character_id')
        initiative = request.POST.get('initiative') or None
        character = get_object_or_404(Character, pk=character_id, owner=request.user)
        Combatant.objects.get_or_create(
            encounter=encounter,
            character=character,
            defaults={
                'hp_current': character.hp_current,
                'hp_max': character.hp_max,
                'initiative': int(initiative) if initiative else None,
            }
        )
        messages.success(request, f'{character.name} added to encounter.')
        return redirect('encounters:detail', pk=pk)


class RemoveCombatantView(LoginRequiredMixin, View):
    def post(self, request, pk, combatant_pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        combatant = get_object_or_404(Combatant, pk=combatant_pk, encounter=encounter)
        name = combatant.character.name
        combatant.delete()
        messages.success(request, f'{name} removed from encounter.')
        return redirect('encounters:detail', pk=pk)


class UpdateHPView(LoginRequiredMixin, View):
    def post(self, request, pk, combatant_pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        combatant = get_object_or_404(Combatant, pk=combatant_pk, encounter=encounter)
        delta_str = request.POST.get('delta', '0')
        try:
            delta = int(delta_str)
        except ValueError:
            delta = 0
        update_hp(combatant, delta)
        return redirect('encounters:detail', pk=pk)


class SetInitiativeView(LoginRequiredMixin, View):
    def post(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        for combatant in encounter.combatants.all():
            val = request.POST.get(f'initiative_{combatant.pk}')
            if val is not None:
                try:
                    combatant.initiative = int(val)
                    combatant.save(update_fields=['initiative'])
                except ValueError:
                    pass
        messages.success(request, 'Initiative order saved.')
        return redirect('encounters:detail', pk=pk)


class CompleteEncounterView(LoginRequiredMixin, View):
    def post(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        encounter.status = EncounterStatus.COMPLETED
        encounter.save(update_fields=['status'])
        messages.success(request, 'Encounter marked as completed.')
        return redirect('encounters:detail', pk=pk)


class BattleMapView(LoginRequiredMixin, View):
    template_name = 'encounters/battle_map.html'

    def get(self, request, pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        combatants = encounter.combatants.select_related('character').all()
        return render(request, self.template_name, {
            'encounter': encounter,
            'combatants': combatants,
            'grid_cols_range': range(encounter.grid_cols),
            'grid_rows_range': range(encounter.grid_rows),
            'combatants_json': json.dumps([
                {
                    'id': c.pk,
                    'name': c.character.name,
                    'is_npc': c.character.is_npc,
                    'is_current_turn': c.is_current_turn,
                    'hp_current': c.hp_current,
                    'hp_max': c.hp_max,
                    'hp_percent': c.hp_percent,
                    'grid_x': c.grid_x,
                    'grid_y': c.grid_y,
                    'initials': (c.character.name[:2]).upper(),
                }
                for c in combatants
            ]),
        })


class UpdatePositionView(LoginRequiredMixin, View):
    def post(self, request, pk, combatant_pk):
        encounter = get_object_or_404(Encounter, pk=pk, owner=request.user)
        combatant = get_object_or_404(Combatant, pk=combatant_pk, encounter=encounter)
        try:
            data = json.loads(request.body)
            x = int(data['grid_x'])
            y = int(data['grid_y'])
        except (KeyError, ValueError, json.JSONDecodeError):
            return JsonResponse({'error': 'Invalid data'}, status=400)
        if not (0 <= x < encounter.grid_cols and 0 <= y < encounter.grid_rows):
            return JsonResponse({'error': 'Out of bounds'}, status=400)
        combatant.grid_x = x
        combatant.grid_y = y
        combatant.save(update_fields=['grid_x', 'grid_y'])
        return JsonResponse({'ok': True, 'grid_x': x, 'grid_y': y})
