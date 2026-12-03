from django import forms

from .models import Annonce


class AnnonceForm(forms.ModelForm):
    class Meta:
        model = Annonce
        fields = ['titre', 'cible', 'date_publication', 'contenu', 'publiee', 'epinglee']
        widgets = {
            'contenu': forms.Textarea(attrs={'rows': 6}),
            'date_publication': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }
        help_texts = {'date_publication': "Une date future programme l'annonce : elle restera invisible jusque-là."}
