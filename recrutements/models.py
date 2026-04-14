from django.db import models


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

    class Meta:
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"