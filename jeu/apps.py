from django.apps import AppConfig


class JeuConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'jeu'
    
    def ready(self):
        # Importer les signaux ici pour éviter les importations circulaires
        import jeu.signals  # Nous créerons ce fichier plus tard
