from django.db import models

# Create your models here.

#catégorie de la formation
class CategorieFormation(models.Model):
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True)


    class Meta:
        verbose_name = "Catégorie de formation"
        verbose_name_plural = "Catégories de formation"


# formation publiée

class Formation(models.Model):
    categorie = models.ForeignKey(CategorieFormation, on_delete=models.CASCADE)
    titre = models.CharField(max_length=255)
    duree = models.CharField(max_length=255)
    modalite= models.CharField(max_length=100)
    image = models.ImageField(upload_to="media/images_formations/", null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    statut_publication = models.BooleanField(default=True)


    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"


#inscriptio  de la formation

class InscriptionFormation(models.Model):
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE)
    nom_complet = models.CharField(max_length=255)
    email = models.EmailField()
    telephone = models.CharField(max_length=50)
    message = models.TextField(blank=True)
    disponiblite= models.CharField(max_length=225)
    date_inscription = models.DateTimeField(auto_now_add=True)


    class Meta:
        verbose_name = "Inscription à une formation"
        verbose_name_plural = "Inscriptions aux formations"


