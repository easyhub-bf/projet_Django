"""
Mixins de contrôle d'accès basés sur les rôles.
Utilisez-les dans vos vues pour restreindre l'accès selon le rôle de l'utilisateur.

Hiérarchie :
  Admin (is_superuser) → accès total
  Gestionnaire (groupe) → lecture + écriture produits
  Lecteur (groupe) → lecture seule
"""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import redirect


def est_admin(user):
    """Retourne True si l'utilisateur est superutilisateur (Admin)."""
    return user.is_authenticated and user.is_superuser


def est_gestionnaire(user):
    """Retourne True si l'utilisateur est Gestionnaire ou Admin."""
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name='Gestionnaire').exists()
    )



# ── Mixin Admin ────────────────────────────────────────────────────────────────
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Réserve la vue aux administrateurs (superutilisateurs) uniquement."""

    def test_func(self):
        return est_admin(self.request.user)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(
                self.request,
                "Accès refusé. Cette fonctionnalité est réservée aux administrateurs."
            )
            return redirect('dashboard')
        return super().handle_no_permission()


# ── Mixin Gestionnaire ─────────────────────────────────────────────────────────
class GestionnaireRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Réserve la vue aux Gestionnaires et Admins."""

    def test_func(self):
        return est_gestionnaire(self.request.user)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(
                self.request,
                "Accès refusé. Vous devez être Gestionnaire pour effectuer cette action."
            )
            return redirect('produit_list')
        return super().handle_no_permission()
