"""
URLs de l'application accounts.
Connexion, déconnexion, inscription, profil, modification du profil,
changement de mot de passe et réinitialisation complète.
"""

from django.urls import path
from . import views

urlpatterns = [
    # ── Authentification de base ──────────────────────────────────────────
    path('connexion/', views.ConnexionView.as_view(), name='login'),
    path('deconnexion/', views.DeconnexionView.as_view(), name='logout'),
    path('inscription/', views.InscriptionView.as_view(), name='register'),

    # ── Profil utilisateur ────────────────────────────────────────────────
    path('profil/', views.ProfilView.as_view(), name='profil'),
    path('profil/modifier/', views.ProfileUpdateView.as_view(), name='profile_edit'),

    # ── Changement de mot de passe (utilisateur connecté) ─────────────────
    path('mot-de-passe/changer/',
         views.CustomPasswordChangeView.as_view(), name='password_change'),

    # ── Réinitialisation de mot de passe (utilisateur non connecté) ────────
    path('mot-de-passe/reinitialiser/',
         views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('mot-de-passe/reinitialiser/envoye/',
         views.CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('mot-de-passe/reinitialiser/<uidb64>/<token>/',
         views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('mot-de-passe/reinitialiser/termine/',
         views.CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
