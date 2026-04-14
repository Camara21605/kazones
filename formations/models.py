from django.db import models


class CategorieFormation(models.Model):
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = "Categorie de formation"
        verbose_name_plural = "Categories de formation"

    def __str__(self):
        return self.nom


NIVEAU_CHOICES = [
    ("debutant", "Debutant"),
    ("intermediaire", "Intermediaire"),
    ("avance", "Avance"),
]

MODALITE_CHOICES = [
    ("presentiel", "Presentiel"),
    ("distanciel", "Distanciel"),
    ("hybride", "Hybride"),
]

DISPONIBILITE_CHOICES = [
    ("immediate", "Immediate"),
    ("1_semaine", "Dans 1 semaine"),
    ("2_semaines", "Dans 2 semaines"),
    ("1_mois", "Dans 1 mois"),
    ("a_preciser", "Autre disponibilite a preciser"),
]


class Formation(models.Model):
    titre = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    duree = models.CharField(max_length=100)
    categorie = models.ForeignKey(CategorieFormation, on_delete=models.CASCADE)
    niveau = models.CharField(max_length=50, choices=NIVEAU_CHOICES)
    modalite = models.CharField(max_length=50, choices=MODALITE_CHOICES)
    image = models.ImageField(upload_to="formations/", blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"

    def __str__(self):
        return self.titre


class ObjectifFormation(models.Model):
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="objectifs",
    )
    contenu = models.TextField()

    def __str__(self):
        return f"Objectif - {self.formation.titre}"


class ProgrammeFormation(models.Model):
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="programmes",
    )
    titre = models.CharField(max_length=255)
    contenu = models.TextField()
    ordre = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.titre


class InscriptionFormation(models.Model):
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="inscriptions",
    )
    nom_complet = models.CharField(max_length=255)
    email = models.EmailField()
    telephone = models.CharField(max_length=50)
    disponibilite = models.CharField(
        max_length=20,
        choices=DISPONIBILITE_CHOICES,
        default="a_preciser",
    )
    message = models.TextField(blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Inscription a une formation"
        verbose_name_plural = "Inscriptions aux formations"
        constraints = [
            models.UniqueConstraint(
                fields=["formation", "email"],
                name="unique_inscription_formation_email",
            ),
            models.UniqueConstraint(
                fields=["formation", "telephone"],
                name="unique_inscription_formation_telephone",
            ),
        ]

    def __str__(self):
        return f"{self.nom_complet} - {self.formation.titre}"

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.telephone = "".join(self.telephone.split())
        super().save(*args, **kwargs)
