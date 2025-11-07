from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseServerError, HttpResponseNotFound
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.template import loader
from django.db.models import Q
from .models import Partie, Coup
import json
import random
import string

def register(request):
    """Vue d'inscription"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('jeu:lobby')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def jeu_local(request):
    """Vue pour une partie locale (hors ligne)"""
    game_mode = request.GET.get('mode', 'pvp')
    board_theme = request.GET.get('theme', 'classic')
    piece_set = request.GET.get('pieces', 'standard')
    
    context = {
        'game_mode': game_mode,
        'board_theme': board_theme,
        'piece_set': piece_set,
        'is_local': True,
    }
    return render(request, 'jeu/jeu_local.html', context)

def generer_code_partie():
    """Génère un code unique de 6 caractères"""
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not Partie.objects.filter(code_partie=code).exists():
            return code

@login_required
def lobby(request):
    """Vue du lobby pour héberger ou rejoindre une partie"""
    mes_parties = Partie.objects.filter(
        (Q(joueur_blanc=request.user) | Q(joueur_noir=request.user)),
        etat__in=[Partie.EN_ATTENTE, Partie.EN_COURS]
    )
    
    context = {
        'mes_parties': mes_parties,
    }
    return render(request, 'jeu/lobby.html', context)

@login_required
@require_http_methods(["POST"])
def heberger_partie(request):
    """Créer une partie avec un code unique"""
    board_theme = request.POST.get('board_theme', 'classic')
    piece_set = request.POST.get('piece_set', 'standard')
    
    # Générer un code unique
    code = generer_code_partie()
    
    # Créer la partie
    partie = Partie.objects.create(
        joueur_blanc=request.user,
        code_partie=code,
        etat=Partie.EN_ATTENTE,
        options={
            'board_theme': board_theme,
            'piece_set': piece_set,
        }
    )
    
    # Initialiser le plateau
    partie.initialiser_plateau()
    
    return JsonResponse({
        'status': 'success',
        'code': code,
        'partie_id': partie.id
    })

@login_required
@require_http_methods(["POST"])
def rejoindre_partie_code(request):
    """Rejoindre une partie avec un code"""
    data = json.loads(request.body)
    code = data.get('code', '').upper()
    
    try:
        partie = Partie.objects.get(code_partie=code, etat=Partie.EN_ATTENTE)
        
        # Vérifier que l'utilisateur n'est pas déjà dans la partie
        if partie.joueur_blanc == request.user:
            return JsonResponse({
                'status': 'error',
                'message': 'Vous êtes déjà l\'hôte de cette partie'
            })
        
        # Rejoindre la partie
        partie.joueur_noir = request.user
        partie.etat = Partie.EN_COURS
        partie.save()
        
        return JsonResponse({
            'status': 'success',
            'redirect': f'/jeu/partie/{partie.id}/'
        })
        
    except Partie.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Code invalide ou partie déjà commencée'
        })

def index(request):
    """Vue principale du jeu avec options de configuration"""
    context = {
        'game_modes': [
            {'value': 'pvp', 'label': 'Joueur contre Joueur'},
            {'value': 'pve_easy', 'label': 'Contre IA (Facile)'},
            {'value': 'pve_medium', 'label': 'Contre IA (Moyen)'},
            {'value': 'pve_hard', 'label': 'Contre IA (Difficile)'},
        ],
        'board_themes': [
            {'value': 'classic', 'label': 'Classique'},
            {'value': 'wood', 'label': 'Bois'},
            {'value': 'marble', 'label': 'Marbre'},
        ],
        'piece_sets': [
            {'value': 'standard', 'label': 'Standard'},
            {'value': 'modern', 'label': 'Moderne'},
            {'value': 'classic', 'label': 'Classique'},
        ]
    }
    return render(request, 'jeu/index.html', context)

@login_required
def nouvelle_partie(request):
    """Créer une nouvelle partie avec options"""
    if request.method == 'POST':
        game_mode = request.POST.get('game_mode', 'pvp')
        board_theme = request.POST.get('board_theme', 'classic')
        piece_set = request.POST.get('piece_set', 'standard')
        
        # Vérifier si l'utilisateur a déjà une partie en cours
        partie_existante = Partie.objects.filter(
            (Q(joueur_blanc=request.user) | Q(joueur_noir=request.user)),
            etat__in=[Partie.EN_ATTENTE, Partie.EN_COURS]
        ).first()
        
        if partie_existante:
            return JsonResponse({
                'status': 'error',
                'message': 'Vous avez déjà une partie en cours',
                'redirect': f'/jeu/partie/{partie_existante.id}/'
            })
        
        # Créer une nouvelle partie avec les options
        partie = Partie.objects.create(
            joueur_blanc=request.user,
            etat=Partie.EN_ATTENTE if game_mode == 'pvp' else Partie.EN_COURS,
            options={
                'game_mode': game_mode,
                'board_theme': board_theme,
                'piece_set': piece_set,
                'ia_difficulty': game_mode.split('_')[-1] if 'pve' in game_mode else None
            }
        )
        
        # Si mode IA, définir l'IA comme deuxième joueur
        if 'pve' in game_mode:
            partie.joueur_noir = None  # L'IA sera gérée côté client
            partie.save()
        
        # Initialiser le plateau de jeu
        partie.initialiser_plateau()
        
        return JsonResponse({
            'status': 'success',
            'redirect': f'/jeu/partie/{partie.id}/',
            'game_mode': game_mode
        })
    
    return JsonResponse({'status': 'error', 'message': 'Méthode non autorisée'}, status=405)

@login_required
def rejoindre_partie(request, partie_id):
    """Rejoindre une partie existante"""
    partie = get_object_or_404(Partie, id=partie_id)
    
    # Vérifier si la partie est en attente de joueur
    if partie.etat != Partie.EN_ATTENTE:
        return redirect('jeu:index')
    
    # Vérifier si l'utilisateur n'est pas déjà dans la partie
    if partie.joueur_blanc != request.user:
        partie.joueur_noir = request.user
        partie.etat = Partie.EN_COURS
        partie.save()
    
    return redirect('jeu:partie', partie_id=partie.id)

@login_required
def partie_detail(request, partie_id):
    """Afficher une partie en cours"""
    partie = get_object_or_404(Partie, id=partie_id)
    
    # Vérifier que l'utilisateur fait partie de la partie
    if partie.joueur_blanc != request.user and partie.joueur_noir != request.user:
        return redirect('jeu:index')
    
    # Déterminer la couleur du joueur
    couleur_joueur = 'blanc' if partie.joueur_blanc == request.user else 'noir'
    
    context = {
        'partie': partie,
        'couleur_joueur': couleur_joueur,
        'plateau': json.dumps(partie.plateau) if partie.plateau else '{}',
    }
    
    return render(request, 'jeu/partie_online.html', context)

@login_required
@require_http_methods(["POST"])
def abandonner_partie(request, partie_id):
    """Abandonner une partie en cours"""
    partie = get_object_or_404(Partie, id=partie_id)
    
    # Vérifier que l'utilisateur fait partie de la partie
    if partie.joueur_blanc != request.user and partie.joueur_noir != request.user:
        return JsonResponse({'status': 'error', 'message': 'Accès non autorisé'}, status=403)
    
    # Marquer la partie comme terminée
    partie.etat = Partie.TERMINEE
    
    # Déterminer le gagnant (l'adversaire)
    if partie.joueur_blanc == request.user:
        partie.gagnant = partie.joueur_noir
    else:
        partie.gagnant = partie.joueur_blanc
    
    partie.save()
    
    return JsonResponse({'status': 'success', 'message': 'Partie abandonnée'})

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def deplacer_pion(request, partie_id):
    """API pour déplacer un pion"""
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Non authentifié'}, status=401)
    
    try:
        data = json.loads(request.body)
        partie = get_object_or_404(Partie, id=partie_id)
        
        # Vérifier que l'utilisateur fait partie de la partie
        if partie.joueur_blanc != request.user and partie.joueur_noir != request.user:
            return JsonResponse({'status': 'error', 'message': 'Accès non autorisé'}, status=403)
        
        # Vérifier que c'est bien le tour du joueur
        if not partie.est_au_tour_de(request.user):
            return JsonResponse({'status': 'error', 'message': 'Ce n\'est pas votre tour'}, status=400)
        
        # Effectuer le déplacement
        origine = data.get('origine')
        cible = data.get('cible')
        
        if not origine or not cible:
            return JsonResponse({'status': 'error', 'message': 'Origine et cible requises'}, status=400)
        
        success, message = partie.deplacer_pion(origine, cible, request.user)
        
        if success:
            # Enregistrer le coup dans l'historique
            Coup.objects.create(
                partie=partie,
                joueur=request.user,
                coup_origine=origine,
                coup_cible=cible,
                piece_mangee=data.get('piece_mangee')
            )
            
            # Vérifier si la partie est terminée
            partie.verifier_fin_de_partie()
            
            return JsonResponse({
                'status': 'success',
                'message': message,
                'plateau': partie.plateau,
                'tour_actuel': partie.tour_actuel,
                'partie_terminee': partie.etat == Partie.TERMINEE,
                'gagnant': partie.gagnant.username if partie.gagnant else None
            })
        else:
            return JsonResponse({'status': 'error', 'message': message}, status=400)
            
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
def liste_parties(request):
    """Lister les parties disponibles"""
    # Parties en attente de joueur
    parties_attente = Partie.objects.filter(
        etat=Partie.EN_ATTENTE
    ).exclude(joueur_blanc=request.user)
    
    # Parties en cours auxquelles l'utilisateur participe
    mes_parties = Partie.objects.filter(
        (Q(joueur_blanc=request.user) | Q(joueur_noir=request.user)),
        etat=Partie.EN_COURS
    )
    
    context = {
        'parties_attente': parties_attente,
        'mes_parties': mes_parties,
    }
    
    return render(request, 'jeu/liste_parties.html', context)

@login_required
def historique_parties(request):
    """Afficher l'historique des parties terminées"""
    # Parties terminées auxquelles l'utilisateur a participé
    parties_terminees = Partie.objects.filter(
        (Q(joueur_blanc=request.user) | Q(joueur_noir=request.user)),
        etat=Partie.TERMINEE
    ).order_by('-date_modification')
    
    # Récupérer les coups pour chaque partie
    for partie in parties_terminees:
        # Utiliser la relation inverse pour éviter l'erreur partie_id
        partie.dernier_coup = partie.coups.last()
    
    context = {
        'parties': parties_terminees,
    }
    
    return render(request, 'jeu/historique_parties.html', context)

# Vues API pour le jeu en temps réel
@login_required
def get_etat_partie(request, partie_id):
    """Récupérer l'état actuel d'une partie"""
    partie = get_object_or_404(Partie, id=partie_id)
    
    # Vérifier que l'utilisateur fait partie de la partie
    if partie.joueur_blanc != request.user and partie.joueur_noir != request.user:
        return JsonResponse({'status': 'error', 'message': 'Accès non autorisé'}, status=403)
    
    return JsonResponse({
        'status': 'success',
        'partie': {
            'id': partie.id,
            'etat': partie.etat,
            'tour_actuel': partie.tour_actuel,
            'plateau': partie.plateau,
            'joueur_blanc': partie.joueur_blanc.username,
            'joueur_noir': partie.joueur_noir.username if partie.joueur_noir else None,
            'gagnant': partie.gagnant.username if partie.gagnant else None,
            'date_creation': partie.date_creation.isoformat(),
        }
    })

@login_required
def get_coups_valides(request, partie_id, position):
    """Récupérer les coups valides pour une position donnée"""
    partie = get_object_or_404(Partie, id=partie_id)
    
    # Vérifier que l'utilisateur fait partie de la partie
    if partie.joueur_blanc != request.user and partie.joueur_noir != request.user:
        return JsonResponse({'status': 'error', 'message': 'Accès non autorisé'}, status=403)
    
    # Vérifier que c'est bien le tour du joueur
    if not partie.est_au_tour_de(request.user):
        return JsonResponse({'status': 'error', 'message': 'Ce n\'est pas votre tour'}, status=400)
    
    # Récupérer les coups valides (à implémenter dans le modèle Partie)
    coups_valides = partie.get_coups_valides(position)
    
    return JsonResponse({
        'status': 'success',
        'coups_valides': coups_valides
    })

# Gestion des erreurs
def handler404(request, exception, template_name='404.html'):
    """Gestion personnalisée des erreurs 404"""
    context = {
        'title': 'Page non trouvée',
        'message': 'La page que vous recherchez semble introuvable.',
    }
    template = loader.get_template(template_name)
    return HttpResponseNotFound(template.render(context, request))

def handler500(request, template_name='500.html'):
    """Gestion personnalisée des erreurs 500"""
    context = {
        'title': 'Erreur serveur',
        'message': 'Une erreur est survenue lors du traitement de votre demande.',
    }
    template = loader.get_template(template_name)
    return HttpResponseServerError(template.render(context, request))
