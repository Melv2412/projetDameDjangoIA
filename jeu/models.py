from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q
import json

class Partie(models.Model):
    # États possibles de la partie
    EN_ATTENTE = 'en_attente'
    EN_COURS = 'en_cours'
    TERMINEE = 'terminee'
    CHOIX_ETAT = [
        (EN_ATTENTE, 'En attente de joueurs'),
        (EN_COURS, 'Partie en cours'),
        (TERMINEE, 'Partie terminée'),
    ]

    # Couleurs des joueurs
    BLANC = 'blanc'
    NOIR = 'noir'
    CHOIX_COULEUR = [
        (BLANC, 'Blanc'),
        (NOIR, 'Noir'),
    ]

    # Champs du modèle
    joueur_blanc = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='parties_blanches',
        null=True,
        blank=True
    )
    
    joueur_noir = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='parties_noires',
        null=True,
        blank=True
    )
    
    etat = models.CharField(
        max_length=20,
        choices=CHOIX_ETAT,
        default=EN_ATTENTE
    )
    
    tour_actuel = models.CharField(
        max_length=10,
        choices=CHOIX_COULEUR,
        default=BLANC
    )
    
    plateau = models.JSONField(default=dict)
    
    code_partie = models.CharField(
        max_length=6,
        unique=True,
        null=True,
        blank=True,
        help_text='Code unique pour rejoindre la partie'
    )
    
    options = models.JSONField(default=dict, blank=True)
    
    gagnant = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='parties_gagnees'
    )
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Partie {self.id} - {self.joueur_blanc} vs {self.joueur_noir or "En attente..."}'

    def initialiser_plateau(self):
        """Initialise le plateau de jeu pour une nouvelle partie."""
        plateau = {}
        
        # Création d'un plateau vide 8x8
        for ligne in range(8):
            for colonne in range(8):
                position = f"{chr(97 + colonne)}{8 - ligne}"  # a1, a2, ..., h8
                
                # Cases noires (où les pions peuvent être placés)
                if (ligne + colonne) % 2 == 1:
                    # Lignes 0-2: pions noirs
                    if ligne < 3:
                        plateau[position] = {
                            'type': 'pion',
                            'couleur': 'noir',
                            'dame': False
                        }
                    # Lignes 5-7: pions blancs
                    elif ligne > 4:
                        plateau[position] = {
                            'type': 'pion',
                            'couleur': 'blanc',
                            'dame': False
                        }
                    # Cases vides
                    else:
                        plateau[position] = None
                # Cases blanches (inaccessibles)
                else:
                    plateau[position] = None
        
        self.plateau = plateau
        self.save()
        return plateau

    def est_au_tour_de(self, joueur):
        """Vérifie si c'est au tour du joueur spécifié."""
        if self.tour_actuel == self.BLANC:
            return joueur == self.joueur_blanc
        else:
            return joueur == self.joueur_noir

    def peut_jouer(self, joueur):
        """Vérifie si le joueur peut jouer dans cette partie."""
        if self.etat != self.EN_COURS:
            return False
            
        if joueur not in [self.joueur_blanc, self.joueur_noir]:
            return False
            
        return self.est_au_tour_de(joueur)

    def deplacer_pion(self, origine, cible, joueur):
        """Déplace un pion d'une position à une autre."""
        # Vérifier que la partie est en cours
        if self.etat != self.EN_COURS:
            return False, "La partie n'est pas en cours."
            
        # Vérifier que c'est bien le tour du joueur
        if not self.est_au_tour_de(joueur):
            return False, "Ce n'est pas votre tour de jouer."
            
        # Vérifier que la case d'origine contient bien un pion
        if origine not in self.plateau or not self.plateau[origine]:
            return False, "Aucun pion sur la case de départ."
            
        # Vérifier que la case cible est valide et vide
        if cible not in self.plateau or self.plateau[cible] is not None:
            return False, "Case cible invalide ou occupée."
            
        # Récupérer le pion à déplacer
        pion = self.plateau[origine]
        couleur_joueur = 'blanc' if joueur == self.joueur_blanc else 'noir'
        
        # Vérifier que le joueur déplace bien son propre pion
        if pion['couleur'] != couleur_joueur:
            return False, "Vous ne pouvez déplacer que vos propres pions."
            
        # Vérifier que le déplacement est valide
        if not self.est_deplacement_valide(origine, cible, pion):
            return False, "Déplacement non autorisé."
            
        # Effectuer le déplacement
        self.plateau[cible] = self.plateau[origine]
        self.plateau[origine] = None
        
        # Vérifier si le pion atteint la dernière rangée pour le promouvoir en dame
        self.promouvoir_en_dame(cible)
        
        # Changer de tour
        self.tour_actuel = self.NOIR if self.tour_actuel == self.BLANC else self.BLANC
        self.save()
        
        return True, "Déplacement effectué avec succès."

    def est_deplacement_valide(self, origine, cible, pion):
        """Vérifie si un déplacement est valide selon les règles du jeu de dames."""
        # Conversion des positions en coordonnées (ligne, colonne)
        col_origine = ord(origine[0]) - ord('a')
        lig_origine = 8 - int(origine[1])
        col_cible = ord(cible[0]) - ord('a')
        lig_cible = 8 - int(cible[1])
        
        # Calcul des différences de position
        delta_lig = lig_cible - lig_origine
        delta_col = col_cible - col_origine
        
        # Pour un pion normal
        if not pion.get('dame', False):
            # Vérifier la direction du déplacement selon la couleur
            if pion['couleur'] == 'blanc':
                direction_valide = delta_lig < 0  # Les blancs vont vers le haut
            else:
                direction_valide = delta_lig > 0  # Les noirs vont vers le bas
                
            if not direction_valide:
                return False
                
            # Vérifier que le déplacement est en diagonale d'une case
            if abs(delta_lig) == 1 and abs(delta_col) == 1:
                return True
                
            # Vérifier la prise en diagonale de deux cases
            if abs(delta_lig) == 2 and abs(delta_col) == 2:
                # Trouver la case intermédiaire
                case_milieu = f"{chr(ord(origine[0]) + delta_col//2)}{int(origine[1]) - delta_lig//2}"
                if case_milieu in self.plateau and self.plateau[case_milieu] is not None:
                    if self.plateau[case_milieu]['couleur'] != pion['couleur']:
                        # Retirer le pion pris
                        self.plateau[case_milieu] = None
                        return True
        
        # Pour une dame (mouvement en diagonale sur plusieurs cases)
        else:
            if abs(delta_lig) == abs(delta_col):
                # Vérifier que toutes les cases intermédiaires sont vides
                step_lig = 1 if delta_lig > 0 else -1
                step_col = 1 if delta_col > 0 else -1
                
                cases_parcourues = 0
                prises = 0
                
                lig, col = lig_origine + step_lig, col_origine + step_col
                while lig != lig_cible and col != col_cible:
                    case = f"{chr(ord('a') + col)}{8 - lig}"
                    if self.plateau[case] is not None:
                        if self.plateau[case]['couleur'] == pion['couleur']:
                            return False  # On ne peut pas sauter par-dessus ses propres pions
                        prises += 1
                        if prises > 1:
                            return False  # On ne peut prendre qu'un pion à la fois
                    lig += step_lig
                    col += step_col
                    cases_parcourues += 1
                
                return cases_parcourues > 0  # Doit se déplacer d'au moins une case
        
        return False

    def promouvoir_en_dame(self, position):
        """Promouvoit un pion en dame s'il atteint la dernière rangée."""
        if position not in self.plateau or not self.plateau[position]:
            return
            
        pion = self.plateau[position]
        ligne = int(position[1])
        
        # Vérifier si le pion atteint la dernière rangée
        if (pion['couleur'] == 'blanc' and ligne == 1) or \
           (pion['couleur'] == 'noir' and ligne == 8):
            pion['dame'] = True
            self.save()

    def verifier_fin_de_partie(self):
        """Vérifie si la partie est terminée et met à jour l'état si nécessaire."""
        # Compter le nombre de pions restants pour chaque joueur
        pions_blancs = 0
        pions_noirs = 0
        
        for case, contenu in self.plateau.items():
            if contenu:
                if contenu['couleur'] == 'blanc':
                    pions_blancs += 1
                else:
                    pions_noirs += 1
        
        # Mettre à jour l'état de la partie si nécessaire
        if pions_blancs == 0:
            self.etat = self.TERMINEE
            self.gagnant = self.joueur_noir
            self.save()
            return True, "Les noirs ont gagné !"
        elif pions_noirs == 0:
            self.etat = self.TERMINEE
            self.gagnant = self.joueur_blanc
            self.save()
            return True, "Les blancs ont gagné !"
            
        # Vérifier si un joueur ne peut plus jouer (pas de coups valides)
        if not self.a_des_coups_valides('blanc'):
            self.etat = self.TERMINEE
            self.gagnant = self.joueur_noir
            self.save()
            return True, "Les noirs gagnent car les blancs ne peuvent plus jouer."
            
        if not self.a_des_coups_valides('noir'):
            self.etat = self.TERMINEE
            self.gagnant = self.joueur_blanc
            self.save()
            return True, "Les blancs gagnent car les noirs ne peuvent plus jouer."
            
        return False, ""

    def a_des_coups_valides(self, couleur):
        """Vérifie s'il existe des coups valides pour un joueur donné."""
        for position, pion in self.plateau.items():
            if pion and pion['couleur'] == couleur:
                if self.trouver_coups_valides(position):
                    return True
        return False

    def trouver_coups_valides(self, position):
        """Trouve tous les coups valides pour un pion donné."""
        if position not in self.plateau or not self.plateau[position]:
            return []
            
        pion = self.plateau[position]
        coups_valides = []
        
        # Convertir la position en coordonnées
        col = ord(position[0]) - ord('a')
        lig = 8 - int(position[1])
        
        # Pour un pion normal
        if not pion.get('dame', False):
            directions = []
            if pion['couleur'] == 'blanc':
                directions = [(-1, -1), (-1, 1)]  # Haut-gauche, haut-droite
            else:
                directions = [(1, -1), (1, 1)]    # Bas-gauche, bas-droite
                
            for d_lig, d_col in directions:
                new_lig = lig + d_lig
                new_col = col + d_col
                
                # Vérifier les limites du plateau
                if 0 <= new_lig < 8 and 0 <= new_col < 8:
                    case = f"{chr(ord('a') + new_col)}{8 - new_lig}"
                    # Case vide à côté
                    if self.plateau[case] is None:
                        coups_valides.append(case)
                    # Pion adverse avec case vide derrière
                    elif self.plateau[case] and self.plateau[case]['couleur'] != pion['couleur']:
                        new_lig += d_lig
                        new_col += d_col
                        if 0 <= new_lig < 8 and 0 <= new_col < 8:
                            case_suivante = f"{chr(ord('a') + new_col)}{8 - new_lig}"
                            if self.plateau[case_suivante] is None:
                                coups_valides.append(case_suivante)
        
        # Pour une dame
        else:
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]  # Les 4 diagonales
            
            for d_lig, d_col in directions:
                for distance in range(1, 8):
                    new_lig = lig + d_lig * distance
                    new_col = col + d_col * distance
                    
                    # Vérifier les limites du plateau
                    if not (0 <= new_lig < 8 and 0 <= new_col < 8):
                        break
                        
                    case = f"{chr(ord('a') + new_col)}{8 - new_lig}"
                    
                    # Si la case est vide, c'est un coup valide
                    if self.plateau[case] is None:
                        coups_valides.append(case)
                    # Si on rencontre un pion, vérifier s'il est possible de sauter par-dessus
                    else:
                        if self.plateau[case]['couleur'] == pion['couleur']:
                            break  # On ne peut pas sauter par-dessus ses propres pions
                        else:
                            # Vérifier la case après le saut
                            next_lig = new_lig + d_lig
                            next_col = new_col + d_col
                            if 0 <= next_lig < 8 and 0 <= next_col < 8:
                                next_case = f"{chr(ord('a') + next_col)}{8 - next_lig}"
                                if self.plateau[next_case] is None:
                                    coups_valides.append(next_case)
                            break  # On ne peut sauter qu'un seul pion à la fois
        
        return coups_valides

    class Meta:
        ordering = ['-date_creation']


class Coup(models.Model):
    """Modèle pour enregistrer les coups joués dans une partie."""
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='coups')
    joueur = models.ForeignKey(User, on_delete=models.CASCADE)
    coup_origine = models.CharField(max_length=10)  # Par exemple: "a3"
    coup_cible = models.CharField(max_length=10)    # Par exemple: "b4"
    piece_mangee = models.CharField(max_length=10, null=True, blank=True)  # Position de la pièce mangée, si applicable
    dame_creee = models.BooleanField(default=False)  # Si le coup a créé une dame
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.joueur.username}: {self.coup_origine} -> {self.coup_cible}"

    class Meta:
        ordering = ['date_creation']
