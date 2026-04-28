from django.urls import path
from . import views

app_name = 'encounters'

urlpatterns = [
    path('', views.EncounterListView.as_view(), name='list'),
    path('create/', views.EncounterCreateView.as_view(), name='create'),
    path('<int:pk>/', views.EncounterDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.EncounterUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete/', views.EncounterDeleteView.as_view(), name='delete'),
    path('<int:pk>/start/', views.EncounterStartView.as_view(), name='start'),
    path('<int:pk>/next-turn/', views.NextTurnView.as_view(), name='next_turn'),
    path('<int:pk>/complete/', views.CompleteEncounterView.as_view(), name='complete'),
    path('<int:pk>/add-combatant/', views.AddCombatantView.as_view(), name='add_combatant'),
    path('<int:pk>/remove-combatant/<int:combatant_pk>/', views.RemoveCombatantView.as_view(), name='remove_combatant'),
    path('<int:pk>/update-hp/<int:combatant_pk>/', views.UpdateHPView.as_view(), name='update_hp'),
    path('<int:pk>/set-initiative/', views.SetInitiativeView.as_view(), name='set_initiative'),
    path('<int:pk>/battle-map/', views.BattleMapView.as_view(), name='battle_map'),
    path('<int:pk>/update-position/<int:combatant_pk>/', views.UpdatePositionView.as_view(), name='update_position'),
]
