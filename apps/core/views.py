from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views import View
from django.shortcuts import redirect, render
from django.contrib import messages
from apps.characters.models import Character
from apps.items.models import Item
from apps.encounters.models import Encounter, EncounterStatus


class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return super().get(request, *args, **kwargs)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx['character_count'] = Character.objects.filter(owner=user).count()
        ctx['item_count'] = Item.objects.filter(owner=user).count()
        ctx['active_encounter_count'] = Encounter.objects.filter(owner=user, status=EncounterStatus.ACTIVE).count()
        ctx['recent_encounters'] = Encounter.objects.filter(owner=user).order_by('-updated_at')[:5]
        ctx['recent_characters'] = Character.objects.filter(owner=user).order_by('-created_at')[:5]
        return ctx


class RegisterView(View):
    template_name = 'registration/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return render(request, self.template_name, {'form': UserCreationForm()})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('core:dashboard')
        return render(request, self.template_name, {'form': form})
