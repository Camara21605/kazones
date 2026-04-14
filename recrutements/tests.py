import shutil
from datetime import timedelta
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from administrateur.models import RetourVisiteur

from .models import Candidature, DemandeRecrutement


class RecrutementFlowTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_dir = Path(__file__).resolve().parent.parent / "test_media_recrutements"
        cls._media_dir.mkdir(exist_ok=True)
        cls._override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)
        super().tearDownClass()

    def create_job(self, **overrides):
        data = {
            "type_besoin": "Assistant administratif",
            "entreprise": "K-OZONE",
            "lieu": "Conakry",
            "mode_travail": DemandeRecrutement.WORK_MODE_ONSITE,
            "description_poste": "Soutenir la coordination administrative et le suivi des dossiers.",
            "mission": "Suivre les dossiers\nCoordonner les echanges",
            "competence_requise": "Organisation\nCommunication",
            "exigence": "Bac+2 minimum",
            "avantages": "Accompagnement d'integration",
            "salaire": "Selon profil",
            "type_contrat": DemandeRecrutement.CONTRACT_CDI,
            "niveau_experience": "2 ans",
            "nombre_postes": 1,
            "email_contact": "jobs@example.com",
            "telephone_contact": "622000000",
            "date_limite": timezone.localdate() + timedelta(days=10),
            "statut": DemandeRecrutement.STATUS_PUBLISHED,
        }
        data.update(overrides)
        return DemandeRecrutement.objects.create(**data)

    def application_payload(self, email="candidate@example.com"):
        return {
            "nom_complet": "Aissatou Barry",
            "email": email,
            "telephone": "620123456",
            "ville": "Conakry",
            "niveau_etude": "Master",
            "experience": "3 ans d'experience en administration.",
            "disponibilite": "immediate",
            "portefeuille_url": "",
            "linkedin_url": "https://linkedin.com/in/aissatou",
            "lettre_motivation": "Je souhaite contribuer rapidement a cette mission.",
            "consentement": "on",
        }

    def test_public_list_only_shows_published_jobs(self):
        self.create_job(type_besoin="Offre publique")
        self.create_job(
            type_besoin="Offre brouillon",
            statut=DemandeRecrutement.STATUS_DRAFT,
        )

        response = self.client.get(reverse("job"))

        self.assertContains(response, "Offre publique")
        self.assertNotContains(response, "Offre brouillon")

    def test_candidate_can_apply_to_open_offer(self):
        job = self.create_job()
        payload = self.application_payload()
        payload["cv_fichier"] = SimpleUploadedFile(
            "cv.pdf",
            b"pdf content",
            content_type="application/pdf",
        )

        response = self.client.post(
            reverse("postuler_job", args=[job.pk]),
            data=payload,
        )

        self.assertRedirects(response, reverse("detail_job", args=[job.pk]))
        self.assertEqual(Candidature.objects.count(), 1)
        candidature = Candidature.objects.get()
        self.assertEqual(candidature.recrutement, job)
        self.assertEqual(candidature.nom_complet, "Aissatou Barry")
        self.assertEqual(candidature.email, "candidate@example.com")

    def test_duplicate_application_for_same_job_is_blocked(self):
        job = self.create_job()
        first_payload = self.application_payload()
        first_payload["cv_fichier"] = SimpleUploadedFile(
            "cv.pdf",
            b"pdf content",
            content_type="application/pdf",
        )
        self.client.post(reverse("postuler_job", args=[job.pk]), data=first_payload)

        second_payload = self.application_payload()
        second_payload["cv_fichier"] = SimpleUploadedFile(
            "cv-2.pdf",
            b"pdf content 2",
            content_type="application/pdf",
        )
        response = self.client.post(
            reverse("postuler_job", args=[job.pk]),
            data=second_payload,
        )

        self.assertEqual(response.status_code, 400)
        self.assertContains(
            response,
            "Une candidature existe deja",
            status_code=400,
        )
        self.assertEqual(Candidature.objects.count(), 1)

    def test_feedback_can_be_submitted_after_application(self):
        job = self.create_job()
        payload = self.application_payload()
        payload["cv_fichier"] = SimpleUploadedFile(
            "cv.pdf",
            b"pdf content",
            content_type="application/pdf",
        )

        response = self.client.post(
            reverse("postuler_job", args=[job.pk]),
            data=payload,
        )

        self.assertRedirects(response, reverse("detail_job", args=[job.pk]))
        self.assertEqual(
            self.client.session["pending_feedback"]["source_type"],
            "job",
        )

        feedback_response = self.client.post(
            reverse("retour_job", args=[job.pk]),
            {
                "note": "5",
                "commentaire": "Le formulaire etait clair et rapide a completer.",
            },
        )

        self.assertRedirects(feedback_response, reverse("detail_job", args=[job.pk]))
        self.assertEqual(RetourVisiteur.objects.count(), 1)
        feedback = RetourVisiteur.objects.get()
        self.assertEqual(feedback.nom_complet, "Aissatou Barry")
        self.assertEqual(feedback.email, "candidate@example.com")
        self.assertEqual(feedback.fonction, "Candidat - Assistant administratif")
        self.assertNotIn("pending_feedback", self.client.session)
