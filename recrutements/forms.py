from pathlib import Path

from django import forms
from django.utils import timezone

from .models import Candidature




class CandidatureForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["nom_complet"].required = True
        self.fields["telephone"].required = True
        self.fields["email"].required = True
        self.fields["cv_fichier"].required = True

    class Meta:
        model = Candidature
        fields = [
            "nom_complet",
            "email",
            "telephone",
            "ville",
            "niveau_etude",
            "age",
            "experience",
            "disponibilite",
            "cv_fichier",
            "portefeuille_url",
            "linkedin_url",
            "lettre_motivation",
            "consentement",
        ]

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_cv_fichier(self):
        cv_fichier = self.cleaned_data.get("cv_fichier")
        if not cv_fichier:
            raise forms.ValidationError("Veuillez joindre votre CV.")

        extension = Path(cv_fichier.name).suffix.lower()
        allowed_extensions = {".pdf", ".doc", ".docx"}
        if extension not in allowed_extensions:
            raise forms.ValidationError(
                "Formats acceptes : PDF, DOC ou DOCX."
            )
        return cv_fichier

    def clean_consentement(self):
        consentement = self.cleaned_data.get("consentement")
        if not consentement:
            raise forms.ValidationError(
                "Vous devez accepter le traitement de vos informations."
            )
        return consentement
