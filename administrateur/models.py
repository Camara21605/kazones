# =============================================================================
#  models.py  —  K-OZONE Admin
#  Chaque modèle correspond exactement aux objets JS du template :
#    Offre            → let OFFRES = [...]
#    Formation        → let FORMATIONS = [...]
#    Actualite        → let ACTUS = [...]
#    User             → let USERS = [...]
#    Entreprise       → let ENTREPRISES = [...]
#    CandidatureOffre → let CAND_OFFRES = [...]
#    CandidatureFormation → let CAND_FORMATIONS = [...]
#    Message          → let MESSAGES = [...]
#    Notification     → let NOTIFICATIONS = [...]
#    ParametresSite   → page-parametres
# =============================================================================

from django.db import models   # Module principal pour définir les modèles Django
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone
from datetime import date


# ===========================
# MANAGER PERSONNALISÉ
# ===========================
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """
        Créer un utilisateur simple
        """
        if not email:
            raise ValueError("L'email est obligatoire")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)

        # Hash du mot de passe
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Créer un super admin
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')

        return self.create_user(email, password, **extra_fields)


# ===========================
# MODELE USER UNIQUE
# ===========================
class User(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = (
        ('admin', 'Administrateur'),
        ('secretaire', 'Sécretaire'),
    )

    # Informations personnelles
    prenom = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=15, unique=True)

    # Rôle
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    #code de vérification 
    reset_code = models.CharField(max_length=6, null=True, blank=True, verbose_name="Code de réinitialisation")

    # Profil
    profil = models.ImageField(upload_to='avatars/', null=True, blank=True)

    # Permissions Django
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # Dates
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    # Manager
    objects = UserManager()

    # Configuration Django
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['prenom', 'nom']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.role})"

    def contact_info(self):
        return f"{self.email} / {self.telephone}"


# ─────────────────────────────────────────────────────────────────────────────
# MESSAGES REÇUS
# Correspond à : let MESSAGES = [{id, nome, email, subject, body, date, read, attachment}]
# ─────────────────────────────────────────────────────────────────────────────

class Message(models.Model):

    name            = models.CharField(max_length=255)          # Nom de l'expéditeur (clé "nome" dans le JS)
    email           = models.EmailField()                        # Email de l'expéditeur
    subject         = models.CharField(max_length=255)          # Sujet du message
    body            = models.TextField()                         # Corps du message
    date            = models.DateTimeField(auto_now_add=True)   # Date de réception (auto)
    read            = models.BooleanField(default=False)         # True = lu | False = non lu
    attachment_name = models.CharField(max_length=255, blank=True, null=True)  # Nom de la pièce jointe
    attachment_url  = models.CharField(max_length=500, blank=True, null=True)  # URL de la pièce jointe

    class Meta:
        ordering = ['-date']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'

    def __str__(self):
        return f'{self.name} — {self.subject}'


# ─────────────────────────────────────────────────────────────────────────────
# NOTIFICATIONS
# Correspond à : let NOTIFICATIONS = [{id, text, icon, type, time, read}]
# ─────────────────────────────────────────────────────────────────────────────

class Notification(models.Model):

    TYPE_CHOICES = [
        ('primary', 'Bleu'),
        ('success', 'Vert'),
        ('warning', 'Orange'),
        ('danger',  'Rouge'),
    ]

    text         = models.CharField(max_length=500)                                    # Texte affiché dans le panel
    icon         = models.CharField(max_length=100, default='bell-fill')               # Icône Bootstrap Icons (ex: "envelope-fill")
    type_notification         = models.CharField(max_length=20, choices=TYPE_CHOICES, default='primary')  # Couleur (primary/success/warning/danger)
    time_display = models.CharField(max_length=50, default='À l\'instant')            # Texte d'heure (ex: "Il y a 5 min")
    read         = models.BooleanField(default=False)                                  # True = lu | False = non lu
    created_at   = models.DateTimeField(auto_now_add=True)                            # Date de création (auto)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return self.text


# ─────────────────────────────────────────────────────────────────────────────
# PARAMÈTRES DU SITE
# Singleton (pk=1 toujours) — correspond à la page-parametres du HTML
# ─────────────────────────────────────────────────────────────────────────────




class ParametresSite(models.Model):
    site_name     = models.CharField(max_length=100, default='K-OZONE')
    contact_email = models.EmailField(default='contact@k-ozone.com')
    telephone     = models.CharField(max_length=30, blank=True, default='')  # ← supprimer unique=True, null=True
    adresse       = models.TextField(default='Conakry, Guinée')

    notif_messages     = models.BooleanField(default=True)
    notif_inscriptions = models.BooleanField(default=True)
    notif_securite     = models.BooleanField(default=False)
    notif_rapports     = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Paramètres du site'

    def __str__(self):
        return f'Paramètres — {self.site_name}'



class RetourVisiteur(models.Model):
    STATUS_PENDING = "en_attente"
    STATUS_PUBLISHED = "publie"
    STATUS_HIDDEN = "masque"

    STATUS_CHOICES = [
        (STATUS_PENDING, "En attente"),
        (STATUS_PUBLISHED, "Publie"),
        (STATUS_HIDDEN, "Masque"),
    ]

    NOTE_CHOICES = [(index, f"{index}/5") for index in range(1, 6)]

    nom_complet = models.CharField(max_length=255)
    email = models.EmailField(blank=True)
    fonction = models.CharField(max_length=255, blank=True)
    note = models.PositiveSmallIntegerField(choices=NOTE_CHOICES)
    commentaire = models.TextField()
    statut = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PUBLISHED,
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Retour visiteur"
        verbose_name_plural = "Retours visiteurs"
        ordering = ["-date_creation"]

    def __str__(self):
        return f"{self.nom_complet} - {self.note}/5"

    @property
    def stars_filled(self):
        return range(self.note)

    @property
    def stars_empty(self):
        return range(5 - self.note)

class AbonneNewsletter(models.Model):
    email = models.EmailField(unique=True)
    date_abonnement = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Abonne newsletter"
        verbose_name_plural = "Abonnes newsletter"

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email

class MessageContact(models.Model):
    fullname = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    objet = models.CharField(max_length=255)
    message = models.TextField()
    consent = models.BooleanField(default=False)
    date_envoi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
