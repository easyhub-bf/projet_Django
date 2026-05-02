"""
Fonctions utilitaires de l'application stock.
On regroupe ici les fonctions réutilisables : génération de référence,
export CSV, statistiques du dashboard.
"""

import csv
from django.http import HttpResponse
from django.db.models import Sum, Count, F
from django.utils import timezone


def generer_reference_produit():
    """
    Génère une référence unique pour un nouveau produit au format PROD-XXXX.
    On cherche le plus grand numéro existant et on l'incrémente.
    """
    from .models import Produit

    dernier = Produit.objects.filter(
        reference__startswith='PROD-'
    ).order_by('-reference').first()

    if dernier:
        try:
            numero = int(dernier.reference.split('-')[1]) + 1
        except (IndexError, ValueError):
            numero = 1
    else:
        numero = 1

    return f'PROD-{numero:04d}'


def export_produits_csv(queryset):
    """
    Génère et retourne une réponse HTTP avec le contenu CSV du stock.
    Le fichier est encodé en UTF-8 avec BOM pour une compatibilité
    maximale avec Excel (qui n'aime pas toujours l'UTF-8 sans BOM).
    """
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    horodatage = timezone.now().strftime('%Y%m%d_%H%M%S')
    response['Content-Disposition'] = f'attachment; filename="stock_export_{horodatage}.csv"'

    # BOM UTF-8 — nécessaire pour que Excel ouvre correctement les accents
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')

    # En-têtes du fichier CSV
    writer.writerow([
        'Référence',
        'Nom du produit',
        'Catégorie',
        'Quantité en stock',
        'Prix unitaire (FCFA)',
        'Valeur du stock (FCFA)',
        'Seuil d\'alerte',
        'Statut',
        'Date d\'ajout',
    ])

    # Données produit par produit
    for produit in queryset:
        writer.writerow([
            produit.reference,
            produit.nom,
            produit.categorie.nom if produit.categorie else 'Non catégorisé',
            produit.quantite,
            produit.prix_unitaire,
            produit.valeur_stock,
            produit.seuil_alerte,
            'ALERTE' if produit.en_alerte else 'Normal',
            produit.date_ajout.strftime('%d/%m/%Y'),
        ])

    return response


def get_stats_dashboard():
    """
    Calcule et retourne toutes les statistiques nécessaires pour le dashboard.
    On fait un minimum de requêtes pour éviter des allers-retours inutiles
    vers la base de données.
    """
    from .models import Produit, Categorie

    produits = Produit.objects.select_related('categorie')

    total_produits = produits.count()
    valeur_totale = produits.aggregate(
        total=Sum(F('quantite') * F('prix_unitaire'))
    )['total'] or 0

    nb_alertes = produits.filter(quantite__lte=F('seuil_alerte')).count()
    nb_categories = Categorie.objects.count()
    produits_rupture = produits.filter(quantite=0).count()

    # Données pour le graphique barres (quantité par catégorie)
    data_categories = list(
        produits.values('categorie__nom')
        .annotate(
            total_quantite=Sum('quantite'),
            total_valeur=Sum(F('quantite') * F('prix_unitaire')),
            nb_produits=Count('id')
        )
        .order_by('-total_quantite')
    )

    return {
        'total_produits': total_produits,
        'valeur_totale': round(float(valeur_totale), 2),
        'nb_alertes': nb_alertes,
        'nb_categories': nb_categories,
        'produits_rupture': produits_rupture,
        'data_categories': data_categories,
    }

