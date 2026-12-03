from decimal import Decimal

from django import forms

from cours.models import Cours

from .models import Evaluation


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['cours', 'type', 'intitule', 'date', 'bareme']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # un enseignant ne peut choisir que ses propres cours (contrôle côté serveur)
        self.fields['cours'].queryset = Cours.objects.visibles_pour(user).select_related('filiere')
        self.fields['cours'].label_from_instance = lambda c: f'{c.code} — {c.intitule}'
        self.fields['cours'].empty_label = 'Choisir un cours'
        if self.instance.pk and self.instance.notes.exists():
            self.fields['cours'].disabled = True
            self.fields['cours'].help_text = 'Des notes sont déjà saisies : le cours ne peut plus être changé.'
            self.fields['bareme'].help_text = ('Des notes sont déjà saisies : le barème ne peut pas '
                                               'descendre sous la meilleure note.')

    def clean_bareme(self):
        bareme = self.cleaned_data['bareme']
        if self.instance.pk:
            meilleure = self.instance.notes.order_by('-valeur').values_list('valeur', flat=True).first()
            if meilleure is not None and bareme < meilleure:
                raise forms.ValidationError(f'Une note de {meilleure:g} est déjà saisie : le barème doit être au moins égal.')
        return bareme


class SaisieNotesForm(forms.Form):
    """Une ligne par étudiant inscrit : note (facultative) et commentaire."""

    def __init__(self, *args, evaluation, inscrits, notes, **kwargs):
        super().__init__(*args, **kwargs)
        self.evaluation = evaluation
        self.inscrits = list(inscrits)
        self.lignes = []
        for etudiant in self.inscrits:
            note = notes.get(etudiant.pk)
            champ_note = f'note_{etudiant.pk}'
            champ_com = f'commentaire_{etudiant.pk}'
            self.fields[champ_note] = forms.DecimalField(
                label=f'Note de {etudiant.nom_complet}', required=False,
                min_value=Decimal('0'), max_value=Decimal(evaluation.bareme), decimal_places=2,
                initial=note.valeur if note else None,
                widget=forms.NumberInput(attrs={'step': '0.25', 'class': 'input-note',
                                                'placeholder': f'/{evaluation.bareme}'}),
                error_messages={
                    'min_value': 'La note ne peut pas être négative.',
                    'max_value': f'La note ne peut pas dépasser {evaluation.bareme}.',
                    'invalid': 'Saisissez un nombre.',
                })
            self.fields[champ_com] = forms.CharField(
                label='Commentaire', required=False, max_length=255,
                initial=note.commentaire if note else '',
                widget=forms.TextInput(attrs={'placeholder': 'Facultatif'}))
            self.lignes.append({'etudiant': etudiant, 'note': self[champ_note],
                                'commentaire': self[champ_com], 'existante': note})
