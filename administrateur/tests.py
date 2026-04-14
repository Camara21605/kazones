from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from administrateur.models import AbonneNewsletter, RetourVisiteur, User
from formations.models import CategorieFormation, Formation
from recrutements.models import DemandeRecrutement


class NewsletterSubscribeViewTests(TestCase):
    def test_valid_submission_creates_subscriber_and_returns_201_json(self):
        response = self.client.post(
            reverse("newsletter_subscribe"),
            {"email": "Visitor@Example.COM "},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.json(),
            {
                "ok": True,
                "created": True,
                "message": "Merci. Votre abonnement a bien ete enregistre.",
            },
        )
        self.assertEqual(AbonneNewsletter.objects.count(), 1)
        self.assertEqual(AbonneNewsletter.objects.get().email, "visitor@example.com")

    def test_duplicate_submission_returns_200_without_creating_duplicate(self):
        AbonneNewsletter.objects.create(email="existing@example.com")

        response = self.client.post(
            reverse("newsletter_subscribe"),
            {"email": "Existing@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ok"], True)
        self.assertEqual(response.json()["created"], False)
        self.assertEqual(AbonneNewsletter.objects.count(), 1)
        self.assertEqual(AbonneNewsletter.objects.get().email, "existing@example.com")

    def test_invalid_email_returns_400_and_does_not_create_subscriber(self):
        response = self.client.post(
            reverse("newsletter_subscribe"),
            {"email": "not-an-email"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["ok"], False)
        self.assertEqual(AbonneNewsletter.objects.count(), 0)


class TableauDeBordNewsletterTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="password123",
            prenom="Admin",
            nom="Kozone",
            telephone="620000001",
            role="admin",
            is_staff=True,
        )

        session = self.client.session
        session["admin_id"] = self.admin.id
        session.save()

    def test_dashboard_displays_newsletter_block_and_total(self):
        AbonneNewsletter.objects.create(email="alice@example.com")
        AbonneNewsletter.objects.create(email="bob@example.com")

        response = self.client.get(reverse("tableau_de_bord"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["newsletter_total"], 2)
        emails = list(
            response.context["newsletter_subscribers_page"].object_list.values_list(
                "email",
                flat=True,
            )
        )
        self.assertEqual(emails, ["bob@example.com", "alice@example.com"])

    def test_newsletter_pagination_uses_newsletter_page_independently(self):
        for index in range(11):
            AbonneNewsletter.objects.create(email=f"subscriber{index}@example.com")

        for index in range(11):
            User.objects.create_user(
                email=f"company{index}@example.com",
                password="password123",
                prenom=f"Responsable {index}",
                nom=f"Entreprise {index}",
                telephone=f"6210000{index:02d}",
                role="entreprise",
            )

        response = self.client.get(
            reverse("tableau_de_bord"),
            {"newsletter_page": 2},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["newsletter_subscribers_page"].number, 2)
        self.assertEqual(response.context["entreprises"].number, 1)
        self.assertEqual(
            list(
                response.context["newsletter_subscribers_page"].object_list.values_list(
                    "email",
                    flat=True,
                )
            ),
            ["subscriber0@example.com"],
        )


class HomePageContentTests(TestCase):
    def test_home_displays_formations_jobs_and_published_testimonials(self):
        categorie = CategorieFormation.objects.create(
            nom="Ressources humaines",
            description="Formation RH",
            slug="rh",
        )
        Formation.objects.create(
            titre="Gestion RH",
            slug="gestion-rh",
            description="Une formation concrete pour structurer la fonction RH.",
            duree="4 semaines",
            categorie=categorie,
            niveau="debutant",
            modalite="presentiel",
            is_active=True,
        )
        DemandeRecrutement.objects.create(
            type_besoin="Charge de recrutement",
            entreprise="K-OZONE",
            lieu="Conakry",
            mode_travail=DemandeRecrutement.WORK_MODE_ONSITE,
            description_poste="Piloter le sourcing et le suivi des candidats.",
            type_contrat=DemandeRecrutement.CONTRACT_CDI,
            date_limite=timezone.localdate() + timedelta(days=15),
            statut=DemandeRecrutement.STATUS_PUBLISHED,
        )
        RetourVisiteur.objects.create(
            nom_complet="Aissatou Barry",
            email="aissatou@example.com",
            fonction="Participante formation - Gestion RH",
            note=5,
            commentaire="Le parcours etait clair et rassurant.",
            statut=RetourVisiteur.STATUS_PUBLISHED,
        )
        RetourVisiteur.objects.create(
            nom_complet="Test Masque",
            note=2,
            commentaire="Ce retour ne doit pas etre visible.",
            statut=RetourVisiteur.STATUS_HIDDEN,
        )

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gestion RH")
        self.assertContains(response, "Charge de recrutement")
        self.assertContains(response, "Le parcours etait clair et rassurant.")
        self.assertNotContains(response, "Ce retour ne doit pas etre visible.")
