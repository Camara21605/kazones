# =========================================
# IMPORTS
# =========================================
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()  # charge le fichier .env

BASE_DIR = Path(__file__).resolve().parent.parent


# =========================================
# SÉCURITÉ
# =========================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-dev-key')

DEBUG = True  # ⚠️ mettre False en production

ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]


# =========================================
# APPLICATIONS
# =========================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Tes apps
    "administrateur",
    "formations",
    "recrutements",
]


# =========================================
# MIDDLEWARE
# =========================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# =========================================
# URLS & TEMPLATES
# =========================================
ROOT_URLCONF = 'k-ozone.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],  # templates globales
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'k-ozone.wsgi.application'

# =========================================
# UTILISATEUR PERSONNALISÉ
# =========================================
AUTH_USER_MODEL = 'administrateur.User'

# =========================================
# BASE DE DONNÉES
# =========================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}




# =========================================
# VALIDATION MOT DE PASSE
# =========================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# =========================================
# LANGUE & TIMEZONE
# =========================================
LANGUAGE_CODE = 'fr-fr'

TIME_ZONE = 'Africa/Conakry'

USE_I18N = True
USE_TZ = True


# =========================================
# FICHIERS STATIQUES
# =========================================
STATIC_URL = '/static/'

STATICFILES_DIRS = [
    BASE_DIR / "static"
]

STATIC_ROOT = BASE_DIR / "staticfiles"


# =========================================
# FICHIERS MEDIA
# =========================================
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / "media"


# =========================================
# EMAIL (SÉCURISÉ)
# =========================================
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True

EMAIL_HOST_USER = os.environ.get('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD')

DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# Email de contact (destination)
# CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'yyh73325@gmail.com')


# =========================================
# PARAMÈTRES PROJET
# =========================================
NOM_DU_SITE = "K-OZONE"


# =========================================
# AUTO FIELD
# =========================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Dans settings.py — pour que @login_required redirige vers ta page login
LOGIN_URL = '/login/'          # ou le nom d'URL exact de ta vue login
LOGIN_REDIRECT_URL = '/'       # après connexion, redirige vers le dashboard