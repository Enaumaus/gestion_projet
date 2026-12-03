from django import forms

from comptes.forms import ProfilCompteForm
from filiere.models import Filiere

from .models import Etudiant


class EtudiantForm(ProfilCompteForm):
    class Meta:
        model = Etudiant
        fields = ['matricule', 'filiere', 'date_inscription']
        widgets = {'date_inscription': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    field_order = ProfilCompteForm.champs_compte + ['matricule', 'filiere', 'date_inscription']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Filiere.objects.filter(statut=Filiere.Statut.ACTIVE)
        if self.instance.pk:  # garder la filière actuelle même si elle a été désactivée
            qs = Filiere.objects.filter(pk=self.instance.filiere_id) | qs
        self.fields['filiere'].queryset = qs.distinct()
        if self.instance.pk and self.instance.inscriptions.exists():
            self.fields['filiere'].help_text = (
                'Attention : changer de filière ne supprime pas les inscriptions existantes aux cours '
                "de l'ancienne filière.")
