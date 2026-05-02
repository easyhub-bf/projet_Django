"""
Configuration de l'administration Django pour l'application stock.
On personnalise l'interface admin pour la rendre plus pratique au quotidien.
"""

from django.contrib import admin
from .models import Produit, Categorie, HistoriqueModification


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'nombre_produits', 'date_creation')
    search_fields = ('nom', 'description')
    ordering = ('nom',)


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = (
        'reference', 'nom', 'categorie', 'quantite',
        'prix_unitaire', 'en_alerte', 'date_modification'
    )
    list_filter = ('categorie', 'date_ajout')
    search_fields = ('nom', 'reference', 'description')
    readonly_fields = ('date_ajout', 'date_modification', 'ajoute_par')
    ordering = ('nom',)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.ajoute_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(HistoriqueModification)
class HistoriqueModificationAdmin(admin.ModelAdmin):
    list_display = ('produit', 'action', 'utilisateur', 'date_action')
    list_filter = ('action', 'date_action')
    search_fields = ('produit__nom', 'utilisateur__username', 'detail')
    readonly_fields = ('date_action',)
    ordering = ('-date_action',)
