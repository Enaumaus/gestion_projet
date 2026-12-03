from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role


class EtudiantQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            # uniquement les étudiants inscrits à l'un de ses cours
            return self.filter(inscriptions__cours__enseignant=user.profil_enseignant).distinct()
        if role == ETUDIANT:
            return self.filter(pk=user.profil_etudiant.pk)
        return self.none()


class Etudiant(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='profil_etudiant', verbose_name='compte utilisateur')
    matricule = models.CharField('matricule', max_length=20, unique=True,
                                 error_messages={'unique': 'Un étudiant utilise déjà ce matricule.'})
    filiere = models.ForeignKey('filiere.Filiere', on_delete=models.PROTECT,
                                related_name='etudiants', verbose_name='filière')
    date_inscription = models.DateField("date d'inscription", default=timezone.localdate)

    objects = EtudiantQuerySet.as_manager()

    class Meta:
        ordering = ['user__last_name', 'user__first_name']
        verbose_name = 'étudiant'

    def __str__(self):
        return f'{self.nom_complet} ({self.matricule})'

    @property
    def nom_complet(self):
        return self.user.get_full_name() or self.user.username

    @property
    def email(self):
        return self.user.email

    def clean(self):
        if self.matricule:
            self.matricule = self.matricule.strip().upper()
        if self.user_id and hasattr(self.user, 'profil_enseignant'):
            raise ValidationError({'user': 'Ce compte est déjà associé à un profil enseignant.'})

    def get_absolute_url(self):
        return reverse('etudiants:detail', args=[self.pk])

    def moyenne_generale(self):
        """Moyenne de toutes ses notes, ramenées sur 20 (None s'il n'a aucune note)."""
        notes = list(self.notes.select_related('evaluation'))
        if not notes:
            return None
        return sum(n.sur_20 for n in notes) / len(notes)
