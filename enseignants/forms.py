from django import forms

from comptes.forms import ProfilCompteForm

from .models import Enseignant


class EnseignantForm(ProfilCompteForm):
    class Meta:
        model = Enseignant
        fields = ['matricule', 'specialite', 'telephone']

    field_order = ProfilCompteForm.champs_compte + ['matricule', 'specialite', 'telephone']
