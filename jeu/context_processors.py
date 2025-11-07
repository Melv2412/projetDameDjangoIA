from django.db.models import Q
from .models import Partie

def user_games(request):
    """
    Ajoute les informations sur les parties de l'utilisateur au contexte global
    """
    context = {}
    
    if request.user.is_authenticated:
        # Parties en cours auxquelles l'utilisateur participe
        context['user_games'] = Partie.objects.filter(
            (Q(joueur_blanc=request.user) | Q(joueur_noir=request.user)),
            etat=Partie.EN_COURS
        )
        
        # Parties en attente créées par l'utilisateur
        context['waiting_games'] = Partie.objects.filter(
            joueur_blanc=request.user,
            etat=Partie.EN_ATTENTE
        )
        
        # Nombre total de parties gagnées
        context['games_won'] = Partie.objects.filter(
            gagnant=request.user
        ).count()
    
    return context
