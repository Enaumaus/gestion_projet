from django import forms

from .models import Filiere


class FiliereForm(forms.ModelForm):
    class Meta:
        model = Filiere
        fields = ['code', 'intitule', 'statut', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}
