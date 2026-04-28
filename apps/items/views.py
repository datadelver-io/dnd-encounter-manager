from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.db import IntegrityError
from .models import Item, ItemType
from .forms import ItemForm, WeaponDetailForm, ArmorDetailForm


class ItemListView(LoginRequiredMixin, ListView):
    template_name = 'items/item_list.html'
    context_object_name = 'items'
    paginate_by = 20

    def get_queryset(self):
        qs = Item.objects.filter(owner=self.request.user)
        item_type = self.request.GET.get('type')
        if item_type:
            qs = qs.filter(item_type=item_type)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['item_types'] = ItemType.choices
        ctx['current_type'] = self.request.GET.get('type', '')
        return ctx


class ItemDetailView(LoginRequiredMixin, DetailView):
    template_name = 'items/item_detail.html'
    context_object_name = 'item'

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)


class ItemCreateView(LoginRequiredMixin, CreateView):
    template_name = 'items/item_form.html'
    form_class = ItemForm
    success_url = reverse_lazy('items:list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['weapon_form'] = WeaponDetailForm(self.request.POST or None, prefix='weapon')
        ctx['armor_form'] = ArmorDetailForm(self.request.POST or None, prefix='armor')
        return ctx

    def form_valid(self, form):
        form.instance.owner = self.request.user
        try:
            response = super().form_valid(form)
        except IntegrityError:
            form.add_error('name', 'You already have an item with this name.')
            return self.form_invalid(form)
        item = self.object
        if item.item_type == 'weapon':
            wf = WeaponDetailForm(self.request.POST, prefix='weapon')
            if wf.is_valid():
                cd = wf.cleaned_data
                if cd.get('damage_dice') and cd.get('damage_type'):
                    wd = wf.save(commit=False)
                    wd.item = item
                    wd.save()
        elif item.item_type == 'armor':
            af = ArmorDetailForm(self.request.POST, prefix='armor')
            if af.is_valid():
                cd = af.cleaned_data
                if cd.get('ac_bonus') is not None and cd.get('armor_type'):
                    ad = af.save(commit=False)
                    ad.item = item
                    ad.save()
        messages.success(self.request, f'"{item.name}" created.')
        return response


class ItemUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'items/item_form.html'
    form_class = ItemForm
    success_url = reverse_lazy('items:list')

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        item = self.object
        weapon_instance = getattr(item, 'weapon_detail', None)
        armor_instance = getattr(item, 'armor_detail', None)
        ctx['weapon_form'] = WeaponDetailForm(
            self.request.POST or None, prefix='weapon', instance=weapon_instance
        )
        ctx['armor_form'] = ArmorDetailForm(
            self.request.POST or None, prefix='armor', instance=armor_instance
        )
        return ctx

    def form_valid(self, form):
        response = super().form_valid(form)
        item = self.object
        if item.item_type == 'weapon':
            weapon_instance = getattr(item, 'weapon_detail', None)
            wf = WeaponDetailForm(self.request.POST, prefix='weapon', instance=weapon_instance)
            if wf.is_valid():
                cd = wf.cleaned_data
                if cd.get('damage_dice') and cd.get('damage_type'):
                    wd = wf.save(commit=False)
                    wd.item = item
                    wd.save()
        elif item.item_type == 'armor':
            armor_instance = getattr(item, 'armor_detail', None)
            af = ArmorDetailForm(self.request.POST, prefix='armor', instance=armor_instance)
            if af.is_valid():
                cd = af.cleaned_data
                if cd.get('ac_bonus') is not None and cd.get('armor_type'):
                    ad = af.save(commit=False)
                    ad.item = item
                    ad.save()
        messages.success(self.request, f'"{item.name}" updated.')
        return response


class ItemDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'items/item_confirm_delete.html'
    success_url = reverse_lazy('items:list')
    context_object_name = 'item'

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, f'"{self.object.name}" deleted.')
        return super().form_valid(form)
