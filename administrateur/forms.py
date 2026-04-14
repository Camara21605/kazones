<<<<<<< HEAD
# Administrateur/forms.py

from django import forms
from recrutements.models import Offre

class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        fields = [
            'titre',
            'entreprise',
            'localisation',
            'type_contrat',
            'salaire',
            'date_limite',
            'description',
            'image'
        ]

        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'entreprise': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'type_contrat': forms.Select(attrs={'class': 'form-control'}),
            'salaire': forms.TextInput(attrs={'class': 'form-control'}),
            'date_limite': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
=======
from django import forms

from .models import RetourVisiteur


class RetourVisiteurForm(forms.ModelForm):
    class Meta:
        model = RetourVisiteur
        fields = ["note", "commentaire"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["note"].required = True
        self.fields["commentaire"].required = True

    def clean_commentaire(self):
        commentaire = self.cleaned_data["commentaire"].strip()
        if len(commentaire) < 10:
            raise forms.ValidationError(
                "Merci de laisser un commentaire un peu plus detaille."
            )
        return commentaire
>>>>>>> developpeur
