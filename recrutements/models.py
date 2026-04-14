from django.db import models
<<<<<<< HEAD


# ==============================
# ENTREPRISE
# ==============================
class Entreprise(models.Model):
    nom_entreprise = models.CharField(max_length=255)
    secteur_activite = models.CharField(max_length=255)
    taille = models.CharField(max_length=100)
    adresse = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    description = models.TextField()
    telephone = models.CharField(max_length=20, blank=True)
    logo = models.ImageField(upload_to="logos_entreprises/", null=True, blank=True)

    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom_entreprise

    class Meta:
        verbose_name = "Entreprise"
        verbose_name_plural = "Entreprises"


# ==============================
# OFFRE D'EMPLOI
# ==============================
class Offre(models.Model):
    TYPE_CONTRAT_CHOICES = [
        ('', ''),
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('Stage', 'Stage'),
        ('Freelance', 'Freelance'),
    ]

    titre = models.CharField(max_length=255)

    # ✅ CORRECTION IMPORTANTE : ForeignKey au lieu de CharField
    entreprise = models.ForeignKey(
        Entreprise,
        on_delete=models.CASCADE,
        related_name="offres"
    )

    localisation = models.CharField(max_length=255, default="Conakry, Guinée")
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, default='CDI')
    salaire = models.CharField(max_length=50, blank=True, null=True)
    date_limite = models.DateField(blank=True, null=True)
    description = models.TextField()
    image = models.ImageField(upload_to='offres/', blank=True, null=True)

    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titre} - {self.entreprise.nom_entreprise}"

    class Meta:
        verbose_name = "Offre"
        verbose_name_plural = "Offres"


# ==============================
# CANDIDAT
# ==============================
class Candidat(models.Model):
    nom_complet = models.CharField(max_length=255)
    date_naissance = models.DateField(null=True, blank=True)
    adresse = models.TextField(blank=True)
    niveau_etude = models.CharField(max_length=255, blank=True)
    experience = models.TextField(blank=True)
    email = models.EmailField(unique=True)
    domaine_competence = models.CharField(max_length=255, blank=True)
    telephone = models.CharField(max_length=20, blank=True)

    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom_complet

    class Meta:
        verbose_name = "Candidat"
        verbose_name_plural = "Candidats"


# ==============================
# CV
# ==============================
class CV(models.Model):
    candidat = models.ForeignKey(
        Candidat,
        on_delete=models.CASCADE,
        related_name="cvs"
    )

    fichier = models.FileField(upload_to="cvs/")
    date_upload = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"CV de {self.candidat.nom_complet}"

    class Meta:
        verbose_name = "CV"
        verbose_name_plural = "CVs"


# ==============================
# CANDIDATURE
# ==============================
class Candidature(models.Model):
    STATUT_CHOICES = [
        ('En cours', 'En cours'),
        ('Acceptée', 'Acceptée'),
        ('Refusée', 'Refusée'),
    ]

    # ✅ CORRECTION : nom clair + relation correcte
    offre = models.ForeignKey(
        Offre,
        on_delete=models.CASCADE,
        related_name="candidatures"
    )

    candidat = models.ForeignKey(
        Candidat,
        on_delete=models.CASCADE,
        related_name="candidatures"
    )

    cv = models.ForeignKey(
        CV,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    telephone = models.CharField(max_length=20)
    email = models.EmailField()
    lettre_motivation = models.TextField(blank=True)

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default="En cours"
    )

    date_candidature = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidat.nom_complet} → {self.offre.titre}"
=======
from django.utils import timezone


class DemandeRecrutement(models.Model):
    CONTRACT_CDI = "cdi"
    CONTRACT_CDD = "cdd"
    CONTRACT_STAGE = "stage"
    CONTRACT_INTERIM = "interim"
    CONTRACT_CONSULTANCE = "consultance"
    CONTRACT_FREELANCE = "freelance"

    TYPE_CONTRAT_CHOICES = [
        (CONTRACT_CDI, "CDI"),
        (CONTRACT_CDD, "CDD"),
        (CONTRACT_STAGE, "Stage"),
        (CONTRACT_INTERIM, "Interim"),
        (CONTRACT_CONSULTANCE, "Consultance"),
        (CONTRACT_FREELANCE, "Freelance"),
    ]

    WORK_MODE_ONSITE = "sur_site"
    WORK_MODE_REMOTE = "distance"
    WORK_MODE_HYBRID = "hybride"

    MODE_TRAVAIL_CHOICES = [
        (WORK_MODE_ONSITE, "Sur site"),
        (WORK_MODE_REMOTE, "A distance"),
        (WORK_MODE_HYBRID, "Hybride"),
    ]

    STATUS_DRAFT = "brouillon"
    STATUS_PUBLISHED = "publiee"
    STATUS_CLOSED = "fermee"
    STATUS_ARCHIVED = "archivee"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Brouillon"),
        (STATUS_PUBLISHED, "Publiee"),
        (STATUS_CLOSED, "Fermee"),
        (STATUS_ARCHIVED, "Archivee"),
    ]

    type_besoin = models.CharField("intitule du poste", max_length=255)
    entreprise = models.CharField("nom de l'entreprise", max_length=255)
    lieu = models.CharField(max_length=255, blank=True)
    mode_travail = models.CharField(
        max_length=20,
        choices=MODE_TRAVAIL_CHOICES,
        default=WORK_MODE_ONSITE,
    )
    description_poste = models.TextField("resume de l'opportunite")
    mission = models.TextField(blank=True)
    competence_requise = models.TextField("profil recherche", blank=True)
    exigence = models.TextField(blank=True)
    avantages = models.TextField(blank=True)
    salaire = models.CharField(max_length=120, blank=True)
    type_contrat = models.CharField(
        max_length=20,
        choices=TYPE_CONTRAT_CHOICES,
        default=CONTRACT_CDI,
    )
    niveau_experience = models.CharField(max_length=120, blank=True)
    nombre_postes = models.PositiveIntegerField(default=1)
    email_contact = models.EmailField(blank=True)
    telephone_contact = models.CharField(max_length=30, blank=True)
    date_limite = models.DateField()
    date_publication = models.DateTimeField(auto_now_add=True)
    date_soumission = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    statut = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PUBLISHED,
    )

    class Meta:
        verbose_name = "Offre de recrutement"
        verbose_name_plural = "Offres de recrutement"
        ordering = ["-date_publication"]

    def __str__(self):
        return f"{self.type_besoin} - {self.entreprise}"

    @property
    def est_ouverte(self):
        return (
            self.statut == self.STATUS_PUBLISHED
            and self.date_limite >= timezone.localdate()
        )

    @property
    def jours_restants(self):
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


class Candidature(models.Model):
    STATUS_NEW = "nouvelle"
    STATUS_REVIEW = "analyse"
    STATUS_SHORTLISTED = "preselection"
    STATUS_ACCEPTED = "retenue"
    STATUS_REJECTED = "rejetee"

    STATUS_CHOICES = [
        (STATUS_NEW, "Nouvelle"),
        (STATUS_REVIEW, "En analyse"),
        (STATUS_SHORTLISTED, "Preselectionnee"),
        (STATUS_ACCEPTED, "Retenue"),
        (STATUS_REJECTED, "Rejetee"),
    ]

    AVAILABILITY_IMMEDIATE = "immediate"
    AVAILABILITY_WEEK = "1_semaine"
    AVAILABILITY_TWO_WEEKS = "2_semaines"
    AVAILABILITY_MONTH = "1_mois"
    AVAILABILITY_OTHER = "autre"

    AVAILABILITY_CHOICES = [
        (AVAILABILITY_IMMEDIATE, "Immediate"),
        (AVAILABILITY_WEEK, "Dans 1 semaine"),
        (AVAILABILITY_TWO_WEEKS, "Dans 2 semaines"),
        (AVAILABILITY_MONTH, "Dans 1 mois"),
        (AVAILABILITY_OTHER, "A preciser"),
    ]

    recrutement = models.ForeignKey(
        DemandeRecrutement,
        on_delete=models.CASCADE,
        related_name="candidatures",
    )
    nom_complet = models.CharField(max_length=225, default="", blank=True)
    telephone = models.CharField(max_length=30)
    email = models.EmailField()
    ville = models.CharField(max_length=255, default="", blank=True)
    niveau_etude = models.CharField(max_length=255, default="", blank=True)
    experience = models.TextField(default="", blank=True)
    disponibilite = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default="",
        blank=True,
    )
    cv_fichier = models.FileField(
        upload_to="candidatures/cv/",
        null=True,
        blank=True,
    )
    portefeuille_url = models.URLField(default="", blank=True)
    linkedin_url = models.URLField(default="", blank=True)
    lettre_motivation = models.TextField(blank=True)
    consentement = models.BooleanField(default=False)
    statut = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )
    date_candidature = models.DateTimeField(auto_now_add=True)
>>>>>>> developpeur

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

    def __str__(self):
        return f"{self.nom_affiche} - {self.recrutement.type_besoin}"

    @property
    def nom_affiche(self):
        return self.nom_complet or self.email
