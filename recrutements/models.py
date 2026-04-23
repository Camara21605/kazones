from django.db import models
from django.utils import timezone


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

    name    = models.CharField(max_length=255)
    secteur = models.CharField(max_length=50, choices=SECTEUR_CHOICES, default='Technologie')
    email   = models.EmailField(unique=True)
    phone   = models.CharField(max_length=30, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    city    = models.CharField(max_length=100, default='Conakry')
    size    = models.CharField(max_length=10, choices=TAILLE_CHOICES, default='1-10')
    status  = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')
    desc    = models.TextField(blank=True, null=True)
    date    = models.DateField(auto_now_add=True)

    # PAS de champ offre=IntegerField ici
    # PAS de @property offre ici non plus
    # La relation inverse "offres" vient du related_name="offres" dans le modèle Offre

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

    WORK_MODE_ONSITE = "sur_site"
    WORK_MODE_REMOTE = "distance"
    WORK_MODE_HYBRID = "hybride"

    MODE_TRAVAIL_CHOICES = [
        (WORK_MODE_ONSITE, "Sur site"),
        (WORK_MODE_REMOTE, "A distance"),
        (WORK_MODE_HYBRID, "Hybride"),
    ]
    STATUS_PENDING   = "pending"
    STATUS_PUBLISHED = "active"    # ← était "published", changer en "active"
    STATUS_CLOSED    = "closed"

    STATUT_CHOICES = [
        (STATUS_PENDING, "En attente"),
        (STATUS_PUBLISHED,  "publié"),
        (STATUS_CLOSED,  "Clôturé"),
    ]

    # Et le champ :
    status = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default=STATUS_PUBLISHED
    )


    titre = models.CharField(max_length=255)

    entreprise = models.ForeignKey(
        "Entreprise",
        on_delete=models.CASCADE,
        related_name="offres"
    )
    mode_travail = models.CharField(
        max_length=20,
        choices=MODE_TRAVAIL_CHOICES,
        default=WORK_MODE_ONSITE,
    )
    localisation = models.CharField(max_length=255, default="Conakry, Guinée")
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, default='CDI')
    salaire = models.CharField(max_length=50, blank=True, null=True)
    date_limite = models.DateField(blank=True, null=True)
    description = models.TextField()
    image = models.ImageField(upload_to='offres/', blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    mission = models.TextField(blank=True)
    competence_requise = models.TextField("profil recherche", blank=True)
    exigence = models.TextField(blank=True)
    avantages = models.TextField(blank=True)
    niveau_experience = models.CharField(max_length=120, blank=True)
    nombre_postes = models.PositiveIntegerField(default=1)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Offre de recrutement"
        verbose_name_plural = "Offres de recrutement"
        ordering = ["-date_creation"]

    def __str__(self):
        return f"{self.titre} - {self.entreprise}"

    @property
    def est_ouverte(self):
        if not self.date_limite:
            return self.status == 'active'
        return (
            self.status == 'active'
            and self.date_limite >= timezone.localdate()
        )

    @property
    def jours_restants(self):
        if not self.date_limite:
            return 0
        return (self.date_limite - timezone.localdate()).days

    @property
    def total_candidatures(self):
        return self.candidatures.count()

    def _split_text(self, value):
        return [line.strip() for line in value.splitlines() if line.strip()]

    @property
    def mission_items(self):
        return self._split_text(self.mission)

    @property
    def competence_items(self):
        return self._split_text(self.competence_requise)

    @property
    def exigence_items(self):
        return self._split_text(self.exigence)

    @property
    def avantage_items(self):
        return self._split_text(self.avantages)



# ─────────────────────────────────────────────────────────────────────────────
# CANDIDATURES OFFRES
# Correspond à : let CAND_OFFRES = [{id, name, email, phone, offre, offreId, date, status, replied, cv, lettre, age, ville}]
# ─────────────────────────────────────────────────────────────────────────────




class Candidature(models.Model):

    # =========================
    # STATUT DE LA CANDIDATURE
    # =========================
    STATUS_NEW = "nouvelle"
    STATUS_REVIEW = "analyse"
    STATUS_SHORTLISTED = "preselection"
    STATUS_ACCEPTED = "retenue"
    STATUS_REJECTED = "rejetee"

    STATUS_CHOICES = [
        (STATUS_NEW, "Nouvelle"),
        (STATUS_REVIEW, "En analyse"),
        (STATUS_SHORTLISTED, "Préselectionnée"),
        (STATUS_ACCEPTED, "Retenue"),
        (STATUS_REJECTED, "Rejetée"),
    ]

    # =========================
    # DISPONIBILITÉ
    # =========================
    AVAILABILITY_IMMEDIATE = "immediate"
    AVAILABILITY_WEEK = "1_semaine"
    AVAILABILITY_TWO_WEEKS = "2_semaines"
    AVAILABILITY_MONTH = "1_mois"
    AVAILABILITY_OTHER = "autre"

    AVAILABILITY_CHOICES = [
        (AVAILABILITY_IMMEDIATE, "Immédiate"),
        (AVAILABILITY_WEEK, "Dans 1 semaine"),
        (AVAILABILITY_TWO_WEEKS, "Dans 2 semaines"),
        (AVAILABILITY_MONTH, "Dans 1 mois"),
        (AVAILABILITY_OTHER, "Autre"),
    ]

    # =========================
    # RELATION OFFRE
    # =========================
    recrutement = models.ForeignKey(
        Offre,
        on_delete=models.CASCADE,
        related_name="candidatures",
    )

    # =========================
    # INFOS CANDIDAT
    # =========================
    nom_complet = models.CharField(max_length=225)
    telephone = models.CharField(max_length=30)
    email = models.EmailField()

    ville = models.CharField(max_length=255, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    niveau_etude = models.CharField(max_length=255, blank=True)

    experience = models.TextField(blank=True)

    # =========================
    # LIENS & FICHIERS
    # =========================
    cv_fichier = models.FileField(
        upload_to="candidatures/cv/",
        null=True,
        blank=True,
    )

    portefeuille_url = models.URLField(default="", null=True, blank=True)
    linkedin_url = models.URLField(default="", null=True, blank=True)

    lettre_motivation = models.TextField(blank=True)

    # =========================
    # LOGIQUE
    # =========================
    disponibilite = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default=AVAILABILITY_IMMEDIATE,
    )

    consentement = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )

    date_candidature = models.DateTimeField(auto_now_add=True)
    replied = models.BooleanField(default=False)

    # =========================
    # META
    # =========================
    class Meta:
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"
        ordering = ["-date_candidature"]

        constraints = [
            models.UniqueConstraint(
                fields=["recrutement", "email"],
                name="unique_candidature_par_offre_et_email",
            )
        ]

        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["status"]),
            models.Index(fields=["recrutement"]),
        ]

    # =========================
    # AFFICHAGE ADMIN
    # =========================
    def __str__(self):
        offre = self.recrutement.titre if self.recrutement else "Sans offre"
        return f"{self.nom_affiche} - {offre}"

    @property
    def nom_affiche(self):
        return self.nom_complet or self.email

## partout il y'a demanderecrutement remplace par offre



# class DemandeRecrutement(models.Model):
#     CONTRACT_CDI = "cdi"
#     CONTRACT_CDD = "cdd"
#     CONTRACT_STAGE = "stage"
#     CONTRACT_INTERIM = "interim"
#     CONTRACT_CONSULTANCE = "consultance"
#     CONTRACT_FREELANCE = "freelance"

#     TYPE_CONTRAT_CHOICES = [
#         (CONTRACT_CDI, "CDI"),
#         (CONTRACT_CDD, "CDD"),
#         (CONTRACT_STAGE, "Stage"),
#         (CONTRACT_INTERIM, "Interim"),
#         (CONTRACT_CONSULTANCE, "Consultance"),
#         (CONTRACT_FREELANCE, "Freelance"),
#     ]

#     WORK_MODE_ONSITE = "sur_site"
#     WORK_MODE_REMOTE = "distance"
#     WORK_MODE_HYBRID = "hybride"

#     MODE_TRAVAIL_CHOICES = [
#         (WORK_MODE_ONSITE, "Sur site"),
#         (WORK_MODE_REMOTE, "A distance"),
#         (WORK_MODE_HYBRID, "Hybride"),
#     ]

#     STATUS_DRAFT = "brouillon"
#     STATUS_PUBLISHED = "publiee"
#     STATUS_CLOSED = "fermee"
#     STATUS_ARCHIVED = "archivee"

#     STATUS_CHOICES = [
#         (STATUS_DRAFT, "Brouillon"),
#         (STATUS_PUBLISHED, "Publiee"),
#         (STATUS_CLOSED, "Fermee"),
#         (STATUS_ARCHIVED, "Archivee"),
#     ]

#     type_besoin = models.CharField("intitule du poste", max_length=255)
#     entreprise = models.CharField("nom de l'entreprise", max_length=255)
#     lieu = models.CharField(max_length=255, blank=True)
#     mode_travail = models.CharField(
#         max_length=20,
#         choices=MODE_TRAVAIL_CHOICES,
#         default=WORK_MODE_ONSITE,
#     )
#     description_poste = models.TextField("resume de l'opportunite")
#     mission = models.TextField(blank=True)
#     competence_requise = models.TextField("profil recherche", blank=True)
#     exigence = models.TextField(blank=True)
#     avantages = models.TextField(blank=True)
#     salaire = models.CharField(max_length=120, blank=True)
#     type_contrat = models.CharField(
#         max_length=20,
#         choices=TYPE_CONTRAT_CHOICES,
#         default=CONTRACT_CDI,
#     )
#     niveau_experience = models.CharField(max_length=120, blank=True)
#     nombre_postes = models.PositiveIntegerField(default=1)
#     email_contact = models.EmailField(blank=True)
#     telephone_contact = models.CharField(max_length=30, blank=True)
#     date_limite = models.DateField()
#     date_publication = models.DateTimeField(auto_now_add=True)
#     date_soumission = models.DateTimeField(auto_now_add=True)
#     date_mise_a_jour = models.DateTimeField(auto_now=True)
#     statut = models.CharField(
#         max_length=20,
#         choices=STATUS_CHOICES,
#         default=STATUS_PUBLISHED,
#     )

#     class Meta:
#         verbose_name = "Offre de recrutement"
#         verbose_name_plural = "Offres de recrutement"
#         ordering = ["-date_publication"]

#     def __str__(self):
#         return f"{self.type_besoin} - {self.entreprise}"

#     @property
#     def est_ouverte(self):
#         return (
#             self.statut == self.STATUS_PUBLISHED
#             and self.date_limite >= timezone.localdate()
#         )

#     @property
#     def jours_restants(self):
#         return (self.date_limite - timezone.localdate()).days

#     @property
#     def total_candidatures(self):
#         return self.candidatures.count()

#     def _split_text(self, value):
#         return [line.strip() for line in value.splitlines() if line.strip()]

#     @property
#     def mission_items(self):
#         return self._split_text(self.mission)

#     @property
#     def competence_items(self):
#         return self._split_text(self.competence_requise)

#     @property
#     def exigence_items(self):
#         return self._split_text(self.exigence)

#     @property
#     def avantage_items(self):
#         return self._split_text(self.avantages)


