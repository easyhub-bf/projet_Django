"""
Formulaires de l'application accounts.
On personnalise les formulaires Django d'authentification pour
ajouter les classes Bootstrap et les champs supplémentaires
dont on a besoin (prénom, nom, email obligatoire).
"""

from django import forms
from django.contrib.auth.forms import (
    UserCreationForm, AuthenticationForm,
    PasswordChangeForm, PasswordResetForm, SetPasswordForm
)
from django.contrib.auth.models import User


# ── HELPERS ──────────────────────────────────────────────────────────────────
def _fc(placeholder, input_class='form-control', **kwargs):
    """Raccourci pour créer des attrs Bootstrap uniformes."""
    return {'class': input_class, 'placeholder': placeholder, **kwargs}


# ── INSCRIPTION ──────────────────────────────────────────────────────────────
class RegisterForm(UserCreationForm):
    """
    Formulaire d'inscription étendu.
    Ajoute prénom, nom et e-mail obligatoire (+ unicité vérifiée).
    """
    first_name = forms.CharField(
        max_length=50, required=True, label='Prénom',
        widget=forms.TextInput(attrs=_fc('Votre prénom'))
    )
    last_name = forms.CharField(
        max_length=50, required=True, label='Nom de famille',
        widget=forms.TextInput(attrs=_fc('Votre nom'))
    )
    email = forms.EmailField(
        required=True, label='Adresse e-mail',
        widget=forms.EmailInput(attrs=_fc('exemple@email.com'))
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email',
                  'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs=_fc("Nom d'utilisateur")),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].label = 'Mot de passe'
        self.fields['password2'].label = 'Confirmer le mot de passe'
        self.fields['username'].help_text = None

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                "Cette adresse e-mail est déjà associée à un compte."
            )
        return email


# ── CONNEXION ────────────────────────────────────────────────────────────────
class LoginForm(AuthenticationForm):
    """Formulaire de connexion avec widgets Bootstrap."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update(
            _fc("Nom d'utilisateur", autofocus=True)
        )
        self.fields['password'].widget.attrs.update(_fc('Mot de passe'))
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['password'].label = 'Mot de passe'


# ── MODIFICATION DU PROFIL ───────────────────────────────────────────────────
class ProfileUpdateForm(forms.ModelForm):
    """
    Formulaire de modification des informations personnelles.
    Permet de changer prénom, nom et adresse e-mail.
    La vérification d'unicité de l'e-mail exclut l'utilisateur courant.
    """
    first_name = forms.CharField(
        max_length=50, required=True, label='Prénom',
        widget=forms.TextInput(attrs=_fc('Votre prénom'))
    )
    last_name = forms.CharField(
        max_length=50, required=True, label='Nom de famille',
        widget=forms.TextInput(attrs=_fc('Votre nom'))
    )
    email = forms.EmailField(
        required=True, label='Adresse e-mail',
        widget=forms.EmailInput(attrs=_fc('exemple@email.com'))
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Exclure l'utilisateur courant de la vérification d'unicité
        qs = User.objects.filter(email=email)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                "Cette adresse e-mail est déjà utilisée par un autre compte."
            )
        return email


# ── CHANGEMENT DE MOT DE PASSE ───────────────────────────────────────────────
class CustomPasswordChangeForm(PasswordChangeForm):
    """
    Formulaire de changement de mot de passe avec widgets Bootstrap.
    Hérite de PasswordChangeForm Django (vérifie l'ancien mot de passe,
    applique les validateurs configurés dans settings.py).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update(
            _fc('Votre mot de passe actuel')
        )
        self.fields['new_password1'].widget.attrs.update(
            _fc('Nouveau mot de passe')
        )
        self.fields['new_password2'].widget.attrs.update(
            _fc('Confirmer le nouveau mot de passe')
        )
        self.fields['old_password'].label = 'Mot de passe actuel'
        self.fields['new_password1'].label = 'Nouveau mot de passe'
        self.fields['new_password2'].label = 'Confirmer le nouveau mot de passe'
        # Supprimer les textes d'aide verbeux — on garde nos propres messages
        self.fields['new_password1'].help_text = None


# ── RÉINITIALISATION MOT DE PASSE (étape 1 : saisie de l'e-mail) ─────────────
class CustomPasswordResetForm(PasswordResetForm):
    """
    Formulaire de demande de réinitialisation de mot de passe.
    L'utilisateur saisit son e-mail ; Django envoie un lien de réinitialisation.
    En développement, l'e-mail s'affiche dans la console (EMAIL_BACKEND console).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update(
            _fc('Votre adresse e-mail')
        )
        self.fields['email'].label = 'Adresse e-mail'


# ── RÉINITIALISATION MOT DE PASSE (étape 3 : nouveau mot de passe) ───────────
class CustomSetPasswordForm(SetPasswordForm):
    """
    Formulaire de définition du nouveau mot de passe après réinitialisation.
    Hérite de SetPasswordForm Django (applique les validateurs Django).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].widget.attrs.update(
            _fc('Nouveau mot de passe')
        )
        self.fields['new_password2'].widget.attrs.update(
            _fc('Confirmer le nouveau mot de passe')
        )
        self.fields['new_password1'].label = 'Nouveau mot de passe'
        self.fields['new_password2'].label = 'Confirmer le nouveau mot de passe'
        self.fields['new_password1'].help_text = None
