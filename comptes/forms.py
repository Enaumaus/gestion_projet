from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class InscriptionForm(UserCreationForm):
    """UserCreationForm du guide, complété par le nom, le prénom et l'email."""

    first_name = forms.CharField(label='Prénom', max_length=150)
    last_name = forms.CharField(label='Nom', max_length=150)
    email = forms.EmailField(label='Adresse email')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Un compte utilise déjà cette adresse email.')
        return email


class ProfilCompteForm(forms.ModelForm):
    """Base des formulaires de profil étudiant / enseignant (administration).

    À la création, l'administrateur choisit un compte Django existant sans profil,
    ou crée le compte dans le même formulaire. Nom, prénom et email sont
    enregistrés sur le compte utilisateur.
    """

    compte_existant = forms.ModelChoiceField(
        label='Compte existant', queryset=User.objects.none(), required=False,
        help_text='Comptes sans profil (par exemple créés via la page d’inscription). '
                  'Laissez vide pour créer un nouveau compte.')
    username = forms.CharField(label="Nom d'utilisateur", max_length=150, required=False)
    password = forms.CharField(label='Mot de passe initial', required=False,
                               widget=forms.PasswordInput(render_value=False),
                               help_text='Obligatoire pour un nouveau compte.')
    first_name = forms.CharField(label='Prénom', max_length=150)
    last_name = forms.CharField(label='Nom', max_length=150)
    email = forms.EmailField(label='Adresse email')

    champs_compte = ['compte_existant', 'username', 'password', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.creation = self.instance.pk is None
        if self.creation:
            self.fields['compte_existant'].queryset = User.objects.filter(
                is_staff=False, is_superuser=False,
                profil_etudiant__isnull=True, profil_enseignant__isnull=True,
            ).order_by('username')
            self.fields['compte_existant'].empty_label = 'Aucun : créer un nouveau compte'
            self.fields['compte_existant'].label_from_instance = (
                lambda u: f'{u.username} — {u.get_full_name() or "sans nom"}')
        else:
            for nom in ('compte_existant', 'username', 'password'):
                del self.fields[nom]
            user = self.instance.user
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email

    def clean(self):
        data = super().clean()
        if not self.creation:
            return data
        if data.get('compte_existant'):
            return data
        username, password = data.get('username'), data.get('password')
        if not username:
            self.add_error('username', "Choisissez un compte existant ou saisissez un nom d'utilisateur.")
        elif User.objects.filter(username__iexact=username).exists():
            self.add_error('username', "Ce nom d'utilisateur est déjà pris.")
        if not password:
            self.add_error('password', 'Un mot de passe est requis pour un nouveau compte.')
        else:
            try:
                validate_password(password, User(username=username or ''))
            except forms.ValidationError as e:
                self.add_error('password', e)
        return data

    def _post_clean(self):
        # rattacher le compte avant la validation du modèle (clean() du profil)
        if self.creation and self.cleaned_data.get('compte_existant'):
            self.instance.user = self.cleaned_data['compte_existant']
        super()._post_clean()

    def save(self, commit=True):
        data = self.cleaned_data
        if self.creation:
            user = data.get('compte_existant')
            if user is None:
                user = User(username=data['username'])
                user.set_password(data['password'])
        else:
            user = self.instance.user
        user.first_name = data['first_name']
        user.last_name = data['last_name']
        user.email = data['email']
        user.save()
        self.instance.user = user
        return super().save(commit=commit)
