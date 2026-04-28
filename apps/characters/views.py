from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from .models import Character, EquipmentSlot
from .forms import CharacterForm, InventoryFormSet
from apps.items.models import Item


class CharacterListView(LoginRequiredMixin, ListView):
    template_name = 'characters/character_list.html'
    context_object_name = 'characters'
    paginate_by = 20

    def get_queryset(self):
        qs = Character.objects.filter(owner=self.request.user)
        char_type = self.request.GET.get('type')
        if char_type == 'pc':
            qs = qs.filter(is_npc=False)
        elif char_type == 'npc':
            qs = qs.filter(is_npc=True)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['current_type'] = self.request.GET.get('type', '')
        return ctx


class CharacterDetailView(LoginRequiredMixin, DetailView):
    template_name = 'characters/character_detail.html'
    context_object_name = 'character'

    def get_queryset(self):
        return Character.objects.filter(owner=self.request.user).prefetch_related(
            'inventory__item', 'equipment_slots__item'
        )


class CharacterCreateView(LoginRequiredMixin, CreateView):
    template_name = 'characters/character_form.html'
    form_class = CharacterForm

    def get_success_url(self):
        return reverse('characters:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, f'"{form.instance.name}" created.')
        return super().form_valid(form)


class CharacterUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'characters/character_form.html'
    form_class = CharacterForm

    def get_queryset(self):
        return Character.objects.filter(owner=self.request.user)

    def get_success_url(self):
        return reverse('characters:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'"{form.instance.name}" updated.')
        return super().form_valid(form)


class CharacterDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'characters/character_confirm_delete.html'
    success_url = reverse_lazy('characters:list')
    context_object_name = 'character'

    def get_queryset(self):
        return Character.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, f'"{self.object.name}" deleted.')
        return super().form_valid(form)


class InventoryManageView(LoginRequiredMixin, View):
    template_name = 'characters/inventory.html'

    def get_character(self, pk):
        return get_object_or_404(Character, pk=pk, owner=self.request.user)

    def get_formset(self, character, data=None):
        qs = character.inventory.all()
        fs = InventoryFormSet(data, instance=character, queryset=qs)
        for form in fs.forms:
            form.fields['item'].queryset = Item.objects.filter(owner=self.request.user)
        return fs

    def get(self, request, pk):
        character = self.get_character(pk)
        formset = self.get_formset(character)
        return render(request, self.template_name, {'character': character, 'formset': formset})

    def post(self, request, pk):
        character = self.get_character(pk)
        formset = self.get_formset(character, data=request.POST)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Inventory updated.')
            return redirect('characters:detail', pk=pk)
        return render(request, self.template_name, {'character': character, 'formset': formset})


class EquipmentManageView(LoginRequiredMixin, View):
    template_name = 'characters/equipment.html'

    def get_character(self, pk):
        return get_object_or_404(Character, pk=pk, owner=self.request.user)

    def get(self, request, pk):
        character = self.get_character(pk)
        slots = character.equipment_slots.select_related('item').all()
        inventory_items = Item.objects.filter(owner=request.user)
        return render(request, self.template_name, {
            'character': character,
            'slots': slots,
            'inventory_items': inventory_items,
        })

    def post(self, request, pk):
        character = self.get_character(pk)
        slots = character.equipment_slots.all()
        inventory_items = Item.objects.filter(owner=request.user)
        for slot in slots:
            field_name = f'slot_{slot.slot}'
            item_id = request.POST.get(field_name)
            if item_id:
                try:
                    slot.item = inventory_items.get(pk=item_id)
                except Item.DoesNotExist:
                    slot.item = None
            else:
                slot.item = None
            slot.save()
        messages.success(request, 'Equipment updated.')
        return redirect('characters:detail', pk=pk)
