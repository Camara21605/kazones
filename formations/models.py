from django.db import models


# ==============================
# CATÉGORIE DE FORMATION
# ==============================
class CategorieFormation(models.Model):
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Catégorie de formation"
        verbose_name_plural = "Catégories de formation"


# ==============================
# FORMATION
# ==============================
class Formation(models.Model):

    # Modalités possibles
    MODALITE_CHOICES = [
        ('Présentiel', 'Présentiel'),
        ('En ligne', 'En ligne'),
        ('Hybride', 'Hybride'),
    ]

    categorie = models.ForeignKey(
        CategorieFormation,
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

    def __str__(self):
        return self.titre

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ['-date_creation']


# ==============================
# INSCRIPTION FORMATION
# ==============================
class InscriptionFormation(models.Model):

    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="inscriptions"
    )

    nom_complet = models.CharField(max_length=255)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    message = models.TextField(blank=True)

    # ✅ Correction orthographe + cohérence
    disponibilite = models.CharField(max_length=255)

    date_inscription = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom_complet} - {self.formation.titre}"

    class Meta:
        verbose_name = "Inscription à une formation"
        verbose_name_plural = "Inscriptions aux formations"
        ordering = ['-date_inscription']