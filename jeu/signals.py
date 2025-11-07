from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import Partie, Coup

@receiver(post_save, sender=Partie)
def initialiser_nouvelle_partie(sender, instance, created, **kwargs):
    """Initialise le plateau lorsqu'une nouvelle partie est créée."""
    if created and not instance.plateau:
        instance.initialiser_plateau()

@receiver(post_save, sender=Coup)
def mettre_a_jour_partie_apres_coup(sender, instance, created, **kwargs):
    """Met à jour l'état de la partie après un coup."""
    if created:
        # Vérifier si la partie est terminée après ce coup
        instance.partie.verifier_fin_de_partie()
