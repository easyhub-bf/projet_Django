"""
Commande de gestion pour créer les groupes/rôles du système.
À exécuter une seule fois après les migrations : python manage.py setup_roles

Trois rôles :
  - Gestionnaire : peut ajouter, modifier, supprimer des produits
  - Lecteur     : consultation uniquement (lecture seule)
  - (Admin)     : géré via is_superuser Django, pas de groupe nécessaire
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType


class Command(BaseCommand):
    help = "Crée les groupes Gestionnaire et Lecteur avec leurs permissions."

    def handle(self, *args, **options):
        # ── Permissions utiles ────────────────────────────────────────────
        # On récupère les permissions liées aux modèles Produit et Categorie
        try:
            from stock.models import Produit, Categorie, HistoriqueModification
            ct_produit = ContentType.objects.get_for_model(Produit)
            ct_categorie = ContentType.objects.get_for_model(Categorie)
            ct_historique = ContentType.objects.get_for_model(HistoriqueModification)

            perm_view_produit    = Permission.objects.get(codename='view_produit',    content_type=ct_produit)
            perm_add_produit     = Permission.objects.get(codename='add_produit',     content_type=ct_produit)
            perm_change_produit  = Permission.objects.get(codename='change_produit',  content_type=ct_produit)
            perm_delete_produit  = Permission.objects.get(codename='delete_produit',  content_type=ct_produit)

            perm_view_categorie   = Permission.objects.get(codename='view_categorie',   content_type=ct_categorie)
            perm_add_categorie    = Permission.objects.get(codename='add_categorie',    content_type=ct_categorie)
            perm_change_categorie = Permission.objects.get(codename='change_categorie', content_type=ct_categorie)

            perm_view_historique  = Permission.objects.get(codename='view_historiquemodification', content_type=ct_historique)

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Erreur lors de la récupération des permissions : {e}"))
            self.stdout.write(self.style.WARNING("Assurez-vous d'avoir exécuté les migrations avant cette commande."))
            return

        # ── Groupe GESTIONNAIRE ───────────────────────────────────────────
        gestionnaire, created = Group.objects.get_or_create(name='Gestionnaire')
        gestionnaire.permissions.set([
            perm_view_produit, perm_add_produit, perm_change_produit, perm_delete_produit,
            perm_view_categorie, perm_add_categorie, perm_change_categorie,
            perm_view_historique,
        ])
        action = "créé" if created else "mis à jour"
        self.stdout.write(self.style.SUCCESS(f"✓ Groupe 'Gestionnaire' {action}."))

        # ── Groupe LECTEUR ────────────────────────────────────────────────
        lecteur, created = Group.objects.get_or_create(name='Lecteur')
        lecteur.permissions.set([
            perm_view_produit,
            perm_view_categorie,
            perm_view_historique,
        ])
        action = "créé" if created else "mis à jour"
        self.stdout.write(self.style.SUCCESS(f"✓ Groupe 'Lecteur' {action}."))

        self.stdout.write(self.style.SUCCESS(
            "\nRôles configurés avec succès !\n"
            "  → Gestionnaire : lecture + ajout + modification + suppression\n"
            "  → Lecteur      : consultation uniquement\n"
            "  → Admin        : accès total via is_superuser (panneau /admin)\n"
        ))
