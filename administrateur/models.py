# =============================================================================
#  models.py  —  K-OZONE Admin
#  Chaque modèle correspond exactement aux objets JS du template :
#    Offre            → let OFFRES = [...]
#    Formation        → let FORMATIONS = [...]
#    Actualite        → let ACTUS = [...]
#    UtilisateurKozone→ let USERS = [...]
#    Entreprise       → let ENTREPRISES = [...]
#    CandidatureOffre → let CAND_OFFRES = [...]
#    CandidatureFormation → let CAND_FORMATIONS = [...]
#    Message          → let MESSAGES = [...]
#    Notification     → let NOTIFICATIONS = [...]
#    ParametresSite   → page-parametres
# =============================================================================

from django.db import models   # Module principal pour définir les modèles Django
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager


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
        ('entreprise', 'Entreprise'),
        ('candidat', "Chercheur d’emploi"),
        ('client', 'Client formation'),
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



<<<<<<< HEAD
=======
class MessageContact(models.Model):
    fullname = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    objet = models.CharField(max_length=255)
    message = models.TextField()
    consent = models.BooleanField(default=False)
    date_envoi = models.DateTimeField(auto_now_add=True)
>>>>>>> developpeur


# ─────────────────────────────────────────────────────────────────────────────
# FORMATIONS
# Correspond à : let FORMATIONS = [{id, title, cat, dur, price, desc, students}]
# ─────────────────────────────────────────────────────────────────────────────
class CategorieFormation(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = 'Catégorie Formation'
        verbose_name_plural = 'Catégories Formations'
class Formation(models.Model):

    # Modalités possibles
    MODALITE_CHOICES = [
        ('Présentiel', 'Présentiel'),
        ('En ligne', 'En ligne'),
        ('Hybride', 'Hybride'),
    ]

    categorie = models.ForeignKey(
        "CategorieFormation",
        on_delete=models.CASCADE,
        related_name="formations"
    )

    titre = models.CharField(max_length=255)
    duree = models.CharField(max_length=255)

    # ✅ Correction avec choix
    modalite = models.CharField(max_length=100, choices=MODALITE_CHOICES)

    description = models.TextField()

    prix = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    # ✅ Correction du chemin (PAS de "media/")
    image = models.ImageField(upload_to="formations/", null=True, blank=True)

    statut_publication = models.BooleanField(default=True)

    date_creation = models.DateTimeField(auto_now_add=True)
    students  = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)

    def __str__(self):
        return self.titre

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ['-id']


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


<<<<<<< HEAD

# ─────────────────────────────────────────────────────────────────────────────



# ─────────────────────────────────────────────────────────────────────────────



# ─────────────────────────────────────────────────────────────────────────────
# ENTREPRISES
# Correspond à : let ENTREPRISES = [{id, name, secteur, email, phone, website, city, size, status, offres, desc, date}]
# ─────────────────────────────────────────────────────────────────────────────

class Entreprise(models.Model):

    SECTEUR_CHOICES = [
        ('Technologie',       'Technologie'),
        ('Finance',           'Finance'),
        ('Télécommunications','Télécommunications'),
        ('Médias',            'Médias'),
        ('RH',                'Ressources Humaines'),
        ('Banque',            'Banque'),
        ('Autre',             'Autre'),
    ]

    TAILLE_CHOICES = [
        ('1-10',   '1–10'),
        ('11-50',  '11–50'),
        ('51-200', '51–200'),
        ('200+',   '200+'),
    ]

    STATUT_CHOICES = [
        ('pending',   'En attente'),
        ('verified',  'Vérifiée'),
        ('suspended', 'Suspendue'),
    ]

    name    = models.CharField(max_length=255)                                              # Nom (id="ent_name")
    secteur = models.CharField(max_length=50, choices=SECTEUR_CHOICES, default='Technologie')  # Secteur (id="ent_secteur")
    email   = models.EmailField(unique=True)                                                 # Email professionnel (id="ent_email")
    phone   = models.CharField(max_length=30, blank=True, null=True)                        # Téléphone (id="ent_phone")
    website = models.URLField(blank=True, null=True)                                        # Site web (id="ent_website")
    city    = models.CharField(max_length=100, default='Conakry')                           # Ville (id="ent_city")
    size    = models.CharField(max_length=10, choices=TAILLE_CHOICES, default='1-10')       # Taille (id="ent_size")
    status  = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')    # Statut (id="ent_status")
    offre  = models.IntegerField(default=0)                                                # Nb offres publiées (colonne "Offres")
    desc    = models.TextField(blank=True, null=True)                                       # Description (id="ent_desc")
    date    = models.DateField(auto_now_add=True)                                           # Date d'ajout (auto)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Entreprise'
        verbose_name_plural = 'Entreprises'

    def __str__(self):
        return self.name



# ─────────────────────────────────────────────────────────────────────────────
# OFFRES D'EMPLOI
# Correspond à : let OFFRES = [{id, title, company, location, status, date, salary, desc}]
# ─────────────────────────────────────────────────────────────────────────────

class Offre(models.Model):
    TYPE_CONTRAT_CHOICES = [
        ('', ''),
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('Stage', 'Stage'),
        ('Freelance', 'Freelance'),
    ]
    STATUT_CHOICES = [
        ('active',  'Actif'),       # Badge vert dans le tableau
        ('pending', 'En attente'),  # Badge orange
        ('closed',  'Clôturé'),     # Badge gris
    ]

    titre = models.CharField(max_length=255)

    # ✅ CORRECTION IMPORTANTE : ForeignKey au lieu de CharField
    entreprise = models.ForeignKey(
        "Entreprise",
        on_delete=models.CASCADE,
        related_name="offres"
    )

    localisation = models.CharField(max_length=255, default="Conakry, Guinée")
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, default='CDI')
    salaire = models.CharField(max_length=50, blank=True, null=True)
    date_limite = models.DateField(blank=True, null=True)
    description = models.TextField()
    status        = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')  # Statut
    image = models.ImageField(upload_to='offres/', blank=True, null=True)

    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titre} - {self.entreprise.name}"

    class Meta:
        ordering = ['-date_creation']        # Tri par date décroissante par défaut
        verbose_name = 'Offre'
        verbose_name_plural = 'Offres'



# ─────────────────────────────────────────────────────────────────────────────
# CANDIDATURES OFFRES
# Correspond à : let CAND_OFFRES = [{id, name, email, phone, offre, offreId, date, status, replied, cv, lettre, age, ville}]
# ─────────────────────────────────────────────────────────────────────────────

class CandidatureOffre(models.Model):

    STATUT_CHOICES = [
        ('pending',   'En attente'),
        ('accepted',  'Acceptée'),
        ('rejected',  'Refusée'),
        ('interview', 'Entretien'),
    ]

    name          = models.CharField(max_length=255)                                      # Nom du candidat
    email         = models.EmailField()                                                   # Email du candidat
    phone         = models.CharField(max_length=30, blank=True, null=True)                # Téléphone
    offre         = models.CharField(max_length=255)                                      # Titre de l'offre (dénormalisé pour le JS)
    offre_id_ref  = models.IntegerField(default=0)                                        # ID de l'offre liée (pour le filtre JS)
    date          = models.DateTimeField(auto_now_add=True)                               # Date de candidature (auto)
    status        = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')  # Statut
    replied       = models.BooleanField(default=False)                                    # True si réponse envoyée
    cv            = models.CharField(max_length=255, blank=True, null=True)              # Nom du fichier CV
    lettre        = models.TextField(blank=True, null=True)                               # Lettre de motivation
    age           = models.IntegerField(blank=True, null=True)                            # Âge du candidat
    ville         = models.CharField(max_length=100, blank=True, null=True)              # Ville du candidat

    class Meta:
        ordering = ['-date']
        verbose_name = 'Candidature Offre'
        verbose_name_plural = 'Candidatures Offres'

    def __str__(self):
        return f'{self.name} → {self.offre}'


# ─────────────────────────────────────────────────────────────────────────────
# CANDIDATURES FORMATIONS
# Correspond à : let CAND_FORMATIONS = [{id, name, email, phone, formation, formationId, date, status, replied, motivation, niveau, ville}]
# ─────────────────────────────────────────────────────────────────────────────

class CandidatureFormation(models.Model):

    STATUT_CHOICES = [
        ('pending',   'En attente'),
        ('accepted',  'Confirmée'),
        ('rejected',  'Refusée'),
        ('completed', 'Terminée'),
    ]

    NIVEAU_CHOICES = [
        ('Débutant',      'Débutant'),
        ('Intermédiaire', 'Intermédiaire'),
        ('Avancé',        'Avancé'),
    ]

    name              = models.CharField(max_length=255)                                      # Nom du candidat
    email             = models.EmailField()                                                    # Email
    phone             = models.CharField(max_length=30, blank=True, null=True)               # Téléphone
    formation         = models.CharField(max_length=255)                                      # Titre formation (dénormalisé pour le JS)
    formation_id_ref  = models.IntegerField(default=0)                                        # ID formation liée (pour le filtre JS)
    date              = models.DateTimeField(auto_now_add=True)                               # Date d'inscription (auto)
    status            = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')  # Statut
    replied           = models.BooleanField(default=False)                                    # True si réponse envoyée
    motivation        = models.TextField(blank=True, null=True)                               # Motivation
    niveau            = models.CharField(max_length=20, choices=NIVEAU_CHOICES, blank=True, null=True)  # Niveau
    ville             = models.CharField(max_length=100, blank=True, null=True)              # Ville

    class Meta:
        ordering = ['-date']
        verbose_name = 'Inscription Formation'
        verbose_name_plural = 'Inscriptions Formations'

    def __str__(self):
        return f'{self.name} → {self.formation}'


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
    type         = models.CharField(max_length=20, choices=TYPE_CHOICES, default='primary')  # Couleur (primary/success/warning/danger)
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

    site_name     = models.CharField(max_length=100, default='K-OZONE')                   # Nom du site
    contact_email = models.EmailField(default='contact@k-ozone.com')                      # Email de contact
    telephone         = models.CharField(max_length=30, default='+224 620 000 000')           # Téléphone
    adresse       = models.TextField(default='Conakry, Guinée')                           # Adresse

    # Préférences de notifications (checkboxes de la card "Notifications")
    notif_messages     = models.BooleanField(default=True)   # "Nouveaux messages"
    notif_inscriptions = models.BooleanField(default=True)   # "Nouvelles inscriptions"
    notif_securite     = models.BooleanField(default=False)  # "Alertes de sécurité"
    notif_rapports     = models.BooleanField(default=True)   # "Rapports hebdomadaires"

    class Meta:
        verbose_name = 'Paramètres du site'

    def __str__(self):
        return f'Paramètres — {self.site_name}'
=======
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
>>>>>>> developpeur
