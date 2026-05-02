"""
Processeurs de contexte globaux.
On injecte ici le nombre d'alertes de stock dans tous les templates
pour que la navbar puisse afficher le badge rouge dynamiquement.
On injecte aussi `est_gestionnaire` pour contrôler l'affichage des boutons CRUD.
"""

from django.db.models import F


def nb_alertes_context(request):
    """
    Injecte dans chaque template :
    - nb_alertes       : nombre de produits sous le seuil d'alerte (badge navbar)
    - est_gestionnaire : True si l'utilisateur est Admin ou Gestionnaire
    """
    if request.user.is_authenticated:
        from stock.models import Produit
        nb_alertes = Produit.objects.filter(quantite__lte=F('seuil_alerte')).count()
        est_gestionnaire = (
            request.user.is_superuser or
            request.user.groups.filter(name='Gestionnaire').exists()
        )
    else:
        nb_alertes = 0
        est_gestionnaire = False

    return {
        'nb_alertes': nb_alertes,
        'est_gestionnaire': est_gestionnaire,
    }
