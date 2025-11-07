from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    # Endpoints pour les parties
    path('parties/', views.liste_parties, name='liste_parties'),
    path('parties/nouvelle/', views.nouvelle_partie, name='nouvelle_partie'),
    path('parties/<int:partie_id>/', views.partie_detail, name='partie_detail'),
    path('parties/<int:partie_id>/rejoindre/', views.rejoindre_partie, name='rejoindre_partie'),
    
    # Gestion des coups
    path('parties/<int:partie_id>/deplacer/', views.deplacer_pion, name='deplacer_pion'),
    path('parties/<int:partie_id>/etat/', views.get_etat_partie, name='etat_partie'),
    path('parties/<int:partie_id>/coups-valides/<str:position>/', views.get_coups_valides, name='coups_valides'),
]
