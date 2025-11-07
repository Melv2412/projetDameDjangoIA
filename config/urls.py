"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from jeu import views

urlpatterns = [
    # Redirection de la page d'accueil vers /jeu/
    path('', RedirectView.as_view(url='/jeu/', permanent=False)),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # Authentification
    path('compte/inscription/', views.register, name='register'),
    path('compte/connexion/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('compte/deconnexion/', auth_views.LogoutView.as_view(next_page='jeu:index'), name='logout'),
    
    # Application jeu
    path('jeu/', include('jeu.urls', namespace='jeu')),
    
    # API
    path('api/', include('jeu.api_urls', namespace='api')),
]

# URLs pour les fichiers médias en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Gestion des erreurs
handler404 = 'jeu.views.handler404'
handler500 = 'jeu.views.handler500'
