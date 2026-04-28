from django.urls import path
from . import views

app_name = 'characters'

urlpatterns = [
    path('', views.CharacterListView.as_view(), name='list'),
    path('create/', views.CharacterCreateView.as_view(), name='create'),
    path('<int:pk>/', views.CharacterDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.CharacterUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete/', views.CharacterDeleteView.as_view(), name='delete'),
    path('<int:pk>/inventory/', views.InventoryManageView.as_view(), name='inventory'),
    path('<int:pk>/equipment/', views.EquipmentManageView.as_view(), name='equipment'),
]
