# Jeu de Dames - Application Django

## Installation et Configuration

### 1. Créer un superutilisateur (pour le mode en ligne)

Pour jouer en mode en ligne, vous devez créer un compte utilisateur. Exécutez la commande suivante dans le terminal :

```bash
python manage.py createsuperuser
```

Suivez les instructions pour créer votre compte :
- Nom d'utilisateur
- Adresse e-mail (optionnel)
- Mot de passe

### 2. Lancer le serveur

```bash
python manage.py runserver
```

### 3. Accéder à l'application

Ouvrez votre navigateur et allez sur : `http://127.0.0.1:8000/`

## Modes de jeu

### Mode Local (pas besoin de connexion)
- **Joueur contre Joueur** : Deux joueurs sur le même ordinateur
- **Contre IA** : Jouez contre l'ordinateur avec 3 niveaux de difficulté
  - Facile
  - Moyen
  - Difficile

### Mode En Ligne (connexion requise)
- Créez une partie et attendez qu'un autre joueur la rejoigne
- Ou rejoignez une partie existante

## Personnalisation

### Thèmes de plateau
- **Classique** : Beige clair et marron
- **Bois** : Tons de bois naturel
- **Marbre** : Gris clair et foncé

### Styles de pièces
- **Standard** : Pièces classiques blanches et noires
- **Moderne** : Design moderne avec bordures colorées
- **Classique** : Style vintage avec tons chauds

## Fonctionnalités

- ✅ Jeu de dames complet avec règles officielles
- ✅ Promotion en dame
- ✅ Captures obligatoires
- ✅ IA avec 3 niveaux de difficulté
- ✅ Mode multijoueur local
- ✅ Mode multijoueur en ligne
- ✅ Historique des coups
- ✅ Compteurs de pièces et dames
- ✅ Interface moderne et responsive

## Technologies utilisées

- Django 5.2
- Tailwind CSS
- JavaScript (Vanilla)
- SQLite (base de données)

## Support

Pour toute question ou problème, consultez la documentation Django : https://docs.djangoproject.com/
