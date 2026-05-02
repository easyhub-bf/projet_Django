"""
Configuration principale du projet Django - Gestion de Stock.
On a regroupé ici tous les paramètres nécessaires au bon fonctionnement
de l'application en environnement de développement.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Clé secrète — à changer en production
SECRET_KEY = 'django-insecure-gestion-stock-2024-clef-secrete-a-modifier-imperativement'

DEBUG = True

ALLOWED_HOSTS = ['*']

# Applications installées
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Bibliothèques tierces
    'crispy_forms',
    'crispy_bootstrap5',
    # Nos applications
    'stock.apps.StockConfig',
    'accounts.apps.AccountsConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Middleware personnalisé pour récupérer l'utilisateur dans les signaux
    'stock.middleware.CurrentUserMiddleware',
]

ROOT_URLCONF = 'gestion_stock.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Processeur personnalisé pour le nombre d'alertes (badge navbar)
                'stock.context_processors.nb_alertes_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'gestion_stock.wsgi.application'

# Base de données SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Validation des mots de passe
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Langue et fuseau horaire
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Ouagadougou'
USE_I18N = True
USE_TZ = True

# Fichiers statiques
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentification — redirections
LOGIN_URL = '/accounts/connexion/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/accounts/connexion/'

# Configuration crispy forms avec Bootstrap 5
CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

# Messages Bootstrap — correspondance des niveaux
from django.contrib.messages import constants as message_levels
MESSAGE_TAGS = {
    message_levels.DEBUG: 'secondary',
    message_levels.INFO: 'info',
    message_levels.SUCCESS: 'success',
    message_levels.WARNING: 'warning',
    message_levels.ERROR: 'danger',
}

# ── SÉCURITÉ ──────────────────────────────────────────────────────────────
# Empêche le clickjacking (chargement dans une <iframe>)
X_FRAME_OPTIONS = 'DENY'
# Empêche le navigateur de deviner le type MIME des fichiers
SECURE_CONTENT_TYPE_NOSNIFF = True
# Active le filtre XSS du navigateur (anciens navigateurs)
SECURE_BROWSER_XSS_FILTER = True
# Durée de vie de la session : 8 heures (28800 secondes)
SESSION_COOKIE_AGE = 28800
# La session expire à la fermeture du navigateur si l'utilisateur ne coche pas "se souvenir"
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ── E-MAIL (réinitialisation de mot de passe) ────────────────────────────
# En développement : les e-mails s'affichent dans la console au lieu d'être envoyés.
# Pour la production, remplacer par un vrai backend SMTP.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'StockPro <noreply@stockpro.bf>'

# ── SÉCURITÉ RÉINITIALISATION MOT DE PASSE ──────────────────────────────
# Le lien de réinitialisation expire après 30 minutes (1800 secondes)
# Django utilise cette valeur pour invalider les tokens trop anciens
PASSWORD_RESET_TIMEOUT = 1800  # 30 minutes
