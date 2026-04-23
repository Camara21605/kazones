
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

