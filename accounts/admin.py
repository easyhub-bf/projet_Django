"""
Configuration de l'administration Django pour la gestion des utilisateurs.
On personnalise UserAdmin pour permettre à l'Admin de :
  - Créer des utilisateurs (Gestionnaire ou Lecteur)
  - Attribuer un rôle (groupe)
  - Modifier le mot de passe directement
  - Activer / désactiver un compte
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html


# ── Désenregistrer le UserAdmin par défaut ────────────────────────────────────
admin.site.unregister(User)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Interface d'administration personnalisée pour les utilisateurs.
    Seul l'Admin (superuser) peut accéder à cette section.
    """

    # ── Colonnes affichées dans la liste ──────────────────────────────────────
    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'afficher_role', 'is_active', 'date_joined'
    )
    list_filter = ('is_active', 'groups', 'is_superuser')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

    # ── Formulaire de MODIFICATION d'un utilisateur existant ─────────────────
    fieldsets = (
        ('Identifiants', {
            'fields': ('username', 'password')
        }),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email')
        }),
        ('Rôle et permissions', {
            'fields': ('groups', 'is_active'),
            'description': (
                'Attribuez un rôle : <strong>Gestionnaire</strong> (ajout/modification/suppression) '
                'ou <strong>Lecteur</strong> (consultation uniquement). '
                'Décochez "Actif" pour désactiver le compte sans le supprimer.'
            ),
        }),
    )

    # ── Formulaire de CRÉATION d'un nouvel utilisateur ────────────────────────
    add_fieldsets = (
        ('Identifiants', {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2'),
        }),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email'),
        }),
        ('Rôle', {
            'fields': ('groups', 'is_active'),
            'description': (
                'Choisissez le rôle : <strong>Gestionnaire</strong> ou <strong>Lecteur</strong>.'
            ),
        }),
    )

    # ── Méthode personnalisée : afficher le rôle avec couleur ─────────────────
    def afficher_role(self, obj):
        if obj.is_superuser:
            return format_html(
                '<span style="color:white; background:#dc3545; '
                'padding:2px 8px; border-radius:4px; font-size:12px;">Admin</span>'
            )
        groupes = obj.groups.all()
        if groupes.filter(name='Gestionnaire').exists():
            return format_html(
                '<span style="color:white; background:#0d6efd; '
                'padding:2px 8px; border-radius:4px; font-size:12px;">Gestionnaire</span>'
            )
        if groupes.filter(name='Lecteur').exists():
            return format_html(
                '<span style="color:white; background:#198754; '
                'padding:2px 8px; border-radius:4px; font-size:12px;">Lecteur</span>'
            )
        return format_html(
            '<span style="color:#6c757d; font-size:12px;">— Aucun rôle —</span>'
        )

    afficher_role.short_description = 'Rôle'

    # ── Restreindre aux non-superusers (l'Admin ne peut pas modifier un autre Admin) ──
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.none()

    def has_module_perms(self, request):
        return request.user.is_superuser
