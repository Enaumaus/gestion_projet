from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

from comptes.roles import ADMIN, ENSEIGNANT, get_role


class EnseignantQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(pk=user.profil_enseignant.pk)
        return self.none()


class Enseignant(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='profil_enseignant', verbose_name='compte utilisateur')
    matricule = models.CharField('matricule', max_length=20, unique=True,
                                 error_messages={'unique': 'Un enseignant utilise déjà ce matricule.'})
    specialite = models.CharField('spécialité', max_length=120)
    telephone = models.CharField(
        'téléphone', max_length=30, blank=True,
        validators=[RegexValidator(r'^\+?[0-9 ]{8,20}$', 'Numéro invalide (chiffres, espaces et + uniquement).')],
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    objects = EnseignantQuerySet.as_manager()

    class Meta:
        ordering = ['user__last_name', 'user__first_name']
        verbose_name = 'enseignant'

    def __str__(self):
        return self.nom_complet

    @property
    def nom_complet(self):
        return self.user.get_full_name() or self.user.username

    @property
    def email(self):
        return self.user.email

    def clean(self):
        if self.user_id and hasattr(self.user, 'profil_etudiant'):
            raise ValidationError({'user': 'Ce compte est déjà associé à un profil étudiant.'})

    def get_absolute_url(self):
        return reverse('enseignants:detail', args=[self.pk])
