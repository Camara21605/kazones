from django.test import TestCase
from django.urls import reverse

from administrateur.models import RetourVisiteur

from .models import CategorieFormation, Formation, InscriptionFormation


class FormationFeedbackFlowTests(TestCase):
    def setUp(self):
        categorie = CategorieFormation.objects.create(
            nom="Bureautique",
            description="Bases bureautiques",
            slug="bureautique",
        )
        self.formation = Formation.objects.create(
            titre="Excel avance",
            slug="excel-avance",
            description="Formation complete pour gagner en productivite.",
            duree="3 semaines",
            categorie=categorie,
            niveau="intermediaire",
            modalite="hybride",
            is_active=True,
        )
        self.autre_formation = Formation.objects.create(
            titre="Word pro",
            slug="word-pro",
            description="Formation de traitement de texte.",
            duree="2 semaines",
            categorie=categorie,
            niveau="debutant",
            modalite="presentiel",
            is_active=True,
        )

    def test_feedback_can_be_submitted_after_registration(self):
        response = self.client.post(
            reverse("inscription_formation", args=[self.formation.slug]),
            {
                "nom": "Mamadou Diallo",
                "email": "mamadou@example.com",
                "telephone": "622111111",
                "disponibilite": "immediate",
                "message": "Je souhaite demarrer rapidement.",
            },
        )

        self.assertRedirects(
            response,
            reverse("detail_formation", args=[self.formation.slug]),
        )
        self.assertEqual(InscriptionFormation.objects.count(), 1)
        self.assertEqual(
            self.client.session["pending_feedback"]["source_type"],
            "formation",
        )

        feedback_response = self.client.post(
            reverse("retour_formation", args=[self.formation.slug]),
            {
                "note": "4",
                "commentaire": "Inscription simple avec des informations tres claires.",
            },
        )

        self.assertRedirects(
            feedback_response,
            reverse("detail_formation", args=[self.formation.slug]),
        )
        self.assertEqual(RetourVisiteur.objects.count(), 1)
        feedback = RetourVisiteur.objects.get()
        self.assertEqual(feedback.nom_complet, "Mamadou Diallo")
        self.assertEqual(feedback.email, "mamadou@example.com")
        self.assertEqual(feedback.fonction, "Participant formation - Excel avance")

    def test_duplicate_email_for_same_formation_is_blocked(self):
        InscriptionFormation.objects.create(
            formation=self.formation,
            nom_complet="Premier inscrit",
            email="mamadou@example.com",
            telephone="622111111",
            disponibilite="immediate",
        )

        response = self.client.post(
            reverse("inscription_formation", args=[self.formation.slug]),
            {
                "nom": "Autre personne",
                "email": "Mamadou@example.com",
                "telephone": "622999999",
                "disponibilite": "1_semaine",
                "message": "Je suis interesse.",
            },
            follow=True,
        )

        self.assertEqual(InscriptionFormation.objects.count(), 1)
        self.assertContains(
            response,
            "Une inscription existe deja avec cette adresse email",
        )

    def test_duplicate_telephone_for_same_formation_is_blocked(self):
        InscriptionFormation.objects.create(
            formation=self.formation,
            nom_complet="Premier inscrit",
            email="premier@example.com",
            telephone="622111111",
            disponibilite="immediate",
        )

        response = self.client.post(
            reverse("inscription_formation", args=[self.formation.slug]),
            {
                "nom": "Autre personne",
                "email": "autre@example.com",
                "telephone": "622 111111",
                "disponibilite": "1_semaine",
                "message": "Je suis interesse.",
            },
            follow=True,
        )

        self.assertEqual(InscriptionFormation.objects.count(), 1)
        self.assertContains(
            response,
            "Une inscription existe deja avec ce numero de telephone",
        )

    def test_same_email_can_register_to_another_formation(self):
        InscriptionFormation.objects.create(
            formation=self.formation,
            nom_complet="Premier inscrit",
            email="mamadou@example.com",
            telephone="622111111",
            disponibilite="immediate",
        )

        response = self.client.post(
            reverse("inscription_formation", args=[self.autre_formation.slug]),
            {
                "nom": "Mamadou Diallo",
                "email": "mamadou@example.com",
                "telephone": "622222222",
                "disponibilite": "immediate",
                "message": "Je veux suivre cette autre formation.",
            },
        )

        self.assertRedirects(
            response,
            reverse("detail_formation", args=[self.autre_formation.slug]),
        )
        self.assertEqual(InscriptionFormation.objects.count(), 2)
