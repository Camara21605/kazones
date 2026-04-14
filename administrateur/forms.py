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