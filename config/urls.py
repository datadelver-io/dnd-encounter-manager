from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

admin.site.site_header = 'D&D Encounter Manager'
admin.site.site_title = 'D&D Admin'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('characters/', include('apps.characters.urls')),
    path('items/', include('apps.items.urls')),
    path('encounters/', include('apps.encounters.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
