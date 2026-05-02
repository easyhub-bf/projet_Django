"""
Vues de l'application accounts.
Gère connexion, déconnexion, inscription, profil, modification du profil,
changement de mot de passe et réinitialisation de mot de passe.
"""

from django.shortcuts import redirect
from django.views.generic import CreateView, TemplateView, UpdateView
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.views import (
    LoginView, LogoutView,
    PasswordChangeView,
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator

from .forms import (
    RegisterForm, LoginForm, ProfileUpdateForm,
    CustomPasswordChangeForm, CustomPasswordResetForm, CustomSetPasswordForm,
)
from .mixins import est_admin
from stock.models import HistoriqueModification


# ── CONNEXION ────────────────────────────────────────────────────────────────
class ConnexionView(LoginView):
    """
    Vue de connexion. Redirige les utilisateurs déjà connectés vers le dashboard.
    """
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Bienvenue, {form.get_user().first_name or form.get_user().username} !'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Identifiants incorrects. Vérifiez votre nom d'utilisateur et votre mot de passe."
        )
        return super().form_invalid(form)


# ── DÉCONNEXION ──────────────────────────────────────────────────────────────
class DeconnexionView(LogoutView):
    """Déconnexion — redirige vers la page de connexion (LOGOUT_REDIRECT_URL)."""
    pass


# ── INSCRIPTION ──────────────────────────────────────────────────────────────
class InscriptionView(CreateView):
    """
    Inscription. Connexion automatique après création du compte.
    Redirige les utilisateurs déjà connectés vers le dashboard.
    """
    model = User
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('dashboard')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save(commit=False)
        user.first_name = form.cleaned_data['first_name']
        user.last_name = form.cleaned_data['last_name']
        user.email = form.cleaned_data['email']
        user.save()
        login(self.request, user)
        messages.success(
            self.request,
            f'Compte créé avec succès. Bienvenue, {user.first_name} !'
        )
        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Des erreurs ont été détectées. Veuillez corriger les champs indiqués."
        )
        return super().form_invalid(form)


# ── PROFIL (lecture seule) ────────────────────────────────────────────────────
class ProfilView(LoginRequiredMixin, TemplateView):
    """
    Page de profil : informations du compte + dernières actions dans l'historique.
    """
    template_name = 'accounts/profil.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Une seule requête : on récupère toutes les actions de l'utilisateur
        toutes_actions = HistoriqueModification.objects.filter(
            utilisateur=self.request.user
        ).select_related('produit').order_by('-date_action')
        context['total_actions'] = toutes_actions.count()
        context['mes_actions'] = toutes_actions[:10]
        return context


# ── MODIFICATION DU PROFIL ───────────────────────────────────────────────────
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """
    Modification des informations personnelles (prénom, nom, e-mail).
    L'utilisateur ne peut modifier que son propre profil.
    """
    model = User
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('profil')

    def get_object(self, queryset=None):
        # Toujours retourner l'utilisateur connecté — jamais un autre
        return self.request.user

    def form_valid(self, form):
        messages.success(
            self.request,
            'Vos informations personnelles ont bien été mises à jour.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Des erreurs ont été détectées. Veuillez corriger les champs indiqués.'
        )
        return super().form_invalid(form)


# ── CHANGEMENT DE MOT DE PASSE ───────────────────────────────────────────────
class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    """
    Changement de mot de passe pour un utilisateur connecté.
    Nécessite la saisie de l'ancien mot de passe (sécurité).
    update_session_auth_hash() maintient la session active après le changement.
    """
    form_class = CustomPasswordChangeForm
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('profil')

    def form_valid(self, form):
        # Maintenir la session active (sinon Django déconnecte l'utilisateur)
        update_session_auth_hash(self.request, form.user)
        messages.success(
            self.request,
            'Votre mot de passe a été modifié avec succès.'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Veuillez corriger les erreurs ci-dessous.'
        )
        return super().form_invalid(form)


# ── RÉINITIALISATION MOT DE PASSE — étape 1 : saisie de l'e-mail ─────────────
@method_decorator(
    user_passes_test(est_admin, login_url='/accounts/connexion/'),
    name='dispatch'
)
class CustomPasswordResetView(PasswordResetView):
    """
    Envoi du lien de réinitialisation par e-mail.
    En développement : l'e-mail s'affiche dans la console (EMAIL_BACKEND console).
    Django ne révèle pas si l'e-mail existe ou non (sécurité anti-énumération).
    """
    form_class = CustomPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')


# ── RÉINITIALISATION MOT DE PASSE — étape 2 : confirmation d'envoi ───────────
class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Confirmation que l'e-mail de réinitialisation a été envoyé."""
    template_name = 'accounts/password_reset_done.html'


# ── RÉINITIALISATION MOT DE PASSE — étape 3 : nouveau mot de passe ───────────
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """
    Saisie du nouveau mot de passe via le lien reçu par e-mail.
    Django vérifie la validité du token (usage unique + expiration 3 jours).
    """
    form_class = CustomSetPasswordForm
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')


# ── RÉINITIALISATION MOT DE PASSE — étape 4 : succès ────────────────────────
class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Confirmation que le mot de passe a bien été réinitialisé."""
    template_name = 'accounts/password_reset_complete.html'
