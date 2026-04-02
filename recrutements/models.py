from django.db import models

# Create your models here.


# Entreprise cherchant des personnels
class Entreprise(models.Model):
    nom_entreprise = models.CharField(max_length=255)
    secteur_activite = models.CharField(max_length=255)
    taille = models.CharField(max_length=100)
    adresse = models.CharField(max_length=225)
    email= models.EmailField(unique=True)
    description = models.TextField()
    logo = models.ImageField(upload_to="media/logos_entreprises/", null=True, blank=True)


    class Meta:
        verbose_name = "Entreprise"
        verbose_name_plural = "Entreprises"



# Demande de recrutement
class DemandeRecrutement(models.Model):
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE)
    type_besoin = models.CharField(max_length=255)
    description_poste = models.TextField()
    mission= models.TextField()
    competence_requise= models.TextField()
    exigence= models.TextField()
    salaire= models.CharField(max_length=50)
    type_contrat= models.CharField(max_length=50)
    date_limite=models.DateField()
    date_publication = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=50, default="En attente")
    date_soumission = models.DateTimeField(auto_now_add=True)


    class Meta:
        verbose_name = "Demande de recrutement"
        verbose_name_plural = "Demandes de recrutement"



# Candidat qui veut postuler 
class Candidat(models.Model):
    nom_complet_candidat= models.CharField(max_length=225)
    date_naissance = models.DateField(null=True, blank=True)
    adresse = models.TextField(blank=True)
    niveau_etude = models.CharField(max_length=255, blank=True)
    experience = models.TextField(blank=True)
    email=models.EmailField(unique=True)
    domaine_competence = models.CharField(max_length=255, blank=True)


    class Meta:
        verbose_name = "Candidat"
        verbose_name_plural = "Candidats"




# CV du candidat
class CV(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE)
    fichier = models.FileField(upload_to="media/cvs/")
    date_upload = models.DateTimeField(auto_now_add=True)


    class Meta:
        verbose_name = "CV"
        verbose_name_plural = "CVs"



# Candidature déjà porstuler 
class Candidature(models.Model):
    recrutement = models.ForeignKey(DemandeRecrutement, on_delete=models.CASCADE)
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE)
    cv = models.ForeignKey(CV, on_delete=models.SET_NULL, null=True, blank=True)
    telephone= models.CharField(max_length=15)
    email= models.EmailField()
    lettre_motivation = models.TextField(blank=True)
    statut = models.CharField(max_length=50, default="En cours")
    date_candidature = models.DateTimeField(auto_now_add=True)


    class Meta:
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"