from django.contrib import admin
from .models import Partie, Coup

@admin.register(Partie)
class PartieAdmin(admin.ModelAdmin):
    list_display = ('id', 'joueur_blanc', 'joueur_noir', 'etat', 'tour_actuel', 'date_creation')
    list_filter = ('etat', 'tour_actuel', 'date_creation')
    search_fields = ('joueur_blanc__username', 'joueur_noir__username')
    date_hierarchy = 'date_creation'

@admin.register(Coup)
class CoupAdmin(admin.ModelAdmin):
    list_display = ('id', 'partie', 'joueur', 'coup_origine', 'coup_cible', 'date_creation')
    list_filter = ('partie', 'joueur', 'date_creation')
    search_fields = ('partie__id', 'joueur__username')
    date_hierarchy = 'date_creation'
