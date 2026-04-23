from django.db import models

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
    # Dans la classe Formation, AVANT les champs, ajouter :
    NIVEAU_CHOICES = [
        ('Débutant', 'Débutant'),
        ('Intermédiaire', 'Intermédiaire'),
        ('Avancé', 'Avancé'),
    ]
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

    slug = models.SlugField(unique=True, blank=True, default='')
    niveau = models.CharField(max_length=50, choices=NIVEAU_CHOICES, blank=True, default='')
    is_active = models.BooleanField(default=True)
    titre = models.CharField(max_length=255)
    duree = models.CharField(max_length=255, blank=True, default='')
    modalite = models.CharField(max_length=100, choices=MODALITE_CHOICES)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    image = models.ImageField(upload_to="formations/", null=True, blank=True)
    statut_publication = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    students  = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            import uuid
            base_slug = slugify(self.titre)
            slug = base_slug
            # Ajoute un suffixe unique si le slug existe déjà
            while Formation.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titre

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ['-id']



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


# ─────────────────────────────────────────────────────────────────────────────
# CANDIDATURES FORMATIONS
# Correspond à : let CAND_FORMATIONS = [{id, name, email, phone, formation, formationId, date, status, replied, motivation, niveau, ville}]
# ─────────────────────────────────────────────────────────────────────────────

class InscriptionFormation(models.Model):
    # Dans la classe CandidatureFormation, ajouter AVANT le champ disponibilite :
    DISPONIBILITE_CHOICES = [
        ('immediate',    'Immédiate'),
        ('1_semaine',    'Dans 1 semaine'),
        ('2_semaines',   'Dans 2 semaines'),
        ('1_mois',       'Dans 1 mois'),
        ('a_preciser',   'À préciser'),
    ]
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
     
    disponibilite = models.CharField(
        max_length=20,
        choices=DISPONIBILITE_CHOICES,
        default="a_preciser",
    )
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="inscriptions",
    )
    niveau            = models.CharField(max_length=20, choices=NIVEAU_CHOICES, blank=True, null=True)  # Niveau
    ville             = models.CharField(max_length=100, blank=True, null=True)  
    status            = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')  # Statut
    replied           = models.BooleanField(default=False) 
    nom_complet = models.CharField(max_length=255)
    email = models.EmailField()
    telephone = models.CharField(max_length=50)
    message = models.TextField(blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)


    class Meta:
        verbose_name = "Inscription a une formation"
        verbose_name_plural = "Inscriptions aux formations"

        ordering = ['-date_inscription']

        constraints = [
            models.UniqueConstraint(
                fields=["formation", "email"],
                name="unique_inscription_formation_mail",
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