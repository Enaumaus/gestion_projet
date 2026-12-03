from django import forms

from cours.models import Cours
from etudiants.models import Etudiant

from .models import Inscription


class InscriptionForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = ['etudiant', 'cours']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['etudiant'].queryset = Etudiant.objects.select_related('user', 'filiere')
        self.fields['etudiant'].label_from_instance = (
            lambda e: f'{e.nom_complet} — {e.matricule} ({e.filiere.code})')
        self.fields['cours'].queryset = Cours.objects.filter(statut=Cours.Statut.ACTIF).select_related('filiere')
        self.fields['cours'].label_from_instance = lambda c: f'{c.code} — {c.intitule} ({c.filiere.code})'
        self.fields['cours'].help_text = "Seuls les cours de la filière de l'étudiant sont acceptés."
        self.fields['etudiant'].empty_label = 'Choisir un étudiant'
        self.fields['cours'].empty_label = 'Choisir un cours'
