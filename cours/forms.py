from django import forms

from enseignants.models import Enseignant
from filiere.models import Filiere

from .models import Cours


class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = ['code', 'intitule', 'filiere', 'enseignant', 'volume_horaire', 'statut', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        filieres = Filiere.objects.filter(statut=Filiere.Statut.ACTIVE)
        if self.instance.pk:
            filieres = filieres | Filiere.objects.filter(pk=self.instance.filiere_id)
        self.fields['filiere'].queryset = filieres.distinct()
        self.fields['enseignant'].queryset = Enseignant.objects.select_related('user')
        self.fields['enseignant'].label_from_instance = lambda e: f'{e.nom_complet} — {e.specialite}'
        self.fields['enseignant'].empty_label = 'Choisir un enseignant'
        self.fields['filiere'].empty_label = 'Choisir une filière'
