"""
Signaux Django pour la gestion automatique de l'historique des modifications.
On utilise post_save et pre_delete sur le modèle Produit pour créer
une entrée dans HistoriqueModification à chaque changement.

Thread-safety : les snapshots avant modification sont stockés dans un
objet threading.local() pour éviter les race conditions en environnement
multi-thread (ex : serveur WSGI avec workers).
"""

import threading
from django.db.models.signals import pre_save, post_save, pre_delete
from django.dispatch import receiver
from .middleware import get_current_user

# Stockage thread-local des snapshots "avant modification"
_local = threading.local()


def _get_snapshots():
    """Retourne le dictionnaire des snapshots pour le thread courant."""
    if not hasattr(_local, 'snapshots'):
        _local.snapshots = {}
    return _local.snapshots


@receiver(pre_save, sender='stock.Produit')
def capturer_snapshot_avant(sender, instance, **kwargs):
    """
    Avant chaque sauvegarde, mémorise l'état actuel du produit
    pour pouvoir comparer avec l'état après modification.
    Ne fait rien si c'est une création (pas de pk existant).
    """
    if instance.pk:
        try:
            ancien = sender.objects.get(pk=instance.pk)
            _get_snapshots()[instance.pk] = ancien.to_dict()
        except sender.DoesNotExist:
            _get_snapshots()[instance.pk] = None


@receiver(post_save, sender='stock.Produit')
def enregistrer_modification_produit(sender, instance, created, **kwargs):
    """
    Après chaque sauvegarde d'un produit, crée une entrée dans l'historique
    avec les informations sur l'action, l'utilisateur et les valeurs avant/après.
    """
    from .models import HistoriqueModification

    utilisateur = get_current_user()
    if utilisateur and not utilisateur.is_authenticated:
        utilisateur = None

    if created:
        HistoriqueModification.objects.create(
            produit=instance,
            utilisateur=utilisateur,
            action='CREATION',
            detail=(
                f'Produit "{instance.nom}" créé avec une quantité '
                f'initiale de {instance.quantite} unité(s).'
            ),
            ancienne_valeur=None,
            nouvelle_valeur=instance.to_dict(),
        )
    else:
        ancienne_valeur = _get_snapshots().pop(instance.pk, None)
        nouvelle_valeur = instance.to_dict()

        changements = []
        if ancienne_valeur:
            for champ, ancienne in ancienne_valeur.items():
                nouvelle = nouvelle_valeur.get(champ)
                if str(ancienne) != str(nouvelle):
                    changements.append(f'{champ} : {ancienne} → {nouvelle}')

        detail = f'Modification du produit "{instance.nom}".'
        if changements:
            detail += ' Changements : ' + ' | '.join(changements)

        HistoriqueModification.objects.create(
            produit=instance,
            utilisateur=utilisateur,
            action='MODIFICATION',
            detail=detail,
            ancienne_valeur=ancienne_valeur,
            nouvelle_valeur=nouvelle_valeur,
        )


@receiver(pre_delete, sender='stock.Produit')
def enregistrer_avant_suppression(sender, instance, **kwargs):
    """
    Enregistre la suppression AVANT que le produit soit effacé.
    Si on attendait post_delete, la contrainte FK empêcherait de créer
    l'entrée d'historique (le produit n'existerait plus).
    """
    from .models import HistoriqueModification

    utilisateur = get_current_user()
    if utilisateur and not utilisateur.is_authenticated:
        utilisateur = None

    HistoriqueModification.objects.create(
        produit=instance,
        utilisateur=utilisateur,
        action='SUPPRESSION',
        detail=(
            f'Produit "{instance.nom}" '
            f'(réf. {instance.reference}) supprimé du stock.'
        ),
        ancienne_valeur=instance.to_dict(),
        nouvelle_valeur=None,
    )
