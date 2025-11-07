from django.urls import path
from . import views

app_name = 'jeu'

urlpatterns = [
    # Vues principales
    path('', views.index, name='index'),
    path('local/', views.jeu_local, name='jeu_local'),
    path('lobby/', views.lobby, name='lobby'),
    path('heberger/', views.heberger_partie, name='heberger_partie'),
    path('rejoindre-code/', views.rejoindre_partie_code, name='rejoindre_partie_code'),
    path('nouvelle-partie/', views.nouvelle_partie, name='nouvelle_partie'),
    path('rejoindre/<int:partie_id>/', views.rejoindre_partie, name='rejoindre_partie'),
    path('partie/<int:partie_id>/', views.partie_detail, name='partie_detail'),
    
    # Gestion des parties
    path('parties/', views.liste_parties, name='liste_parties'),
    path('historique/', views.historique_parties, name='historique'),
    
    # API pour le jeu
    path('api/partie/<int:partie_id>/deplacer/', views.deplacer_pion, name='deplacer_pion'),
    path('api/partie/<int:partie_id>/etat/', views.get_etat_partie, name='get_etat_partie'),
    path('api/partie/<int:partie_id>/abandonner/', views.abandonner_partie, name='abandonner_partie'),
    path('api/partie/<int:partie_id>/coups-valides/<str:position>/', 
         views.get_coups_valides, name='get_coups_valides'),
]
