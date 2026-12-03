from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role


class CoursQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(enseignant=user.profil_enseignant)
        if role == ETUDIANT:
            return self.filter(filiere=user.profil_etudiant.filiere_id, statut=Cours.Statut.ACTIF)
        return self.none()


class Cours(models.Model):
    class Statut(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        INACTIF = 'inactif', 'Inactif'

    code = models.CharField('code', max_length=20, unique=True,
                            help_text='Code unique, par exemple GL101.',
                            error_messages={'unique': 'Un cours utilise déjà ce code.'})
    intitule = models.CharField('intitulé', max_length=150)
    description = models.TextField('description', blank=True)
    filiere = models.ForeignKey('filiere.Filiere', on_delete=models.PROTECT,
                                related_name='cours', verbose_name='filière')
    enseignant = models.ForeignKey('enseignants.Enseignant', on_delete=models.PROTECT,
                                   related_name='cours', verbose_name='enseignant responsable')
    volume_horaire = models.PositiveSmallIntegerField(
        'volume horaire (h)', validators=[MinValueValidator(1), MaxValueValidator(500)],
        help_text='Nombre total d’heures, entre 1 et 500.')
    statut = models.CharField('statut', max_length=10, choices=Statut.choices, default=Statut.ACTIF)
    date_creation = models.DateTimeField(auto_now_add=True)

    objects = CoursQuerySet.as_manager()

    class Meta:
        ordering = ['code']
        verbose_name = 'cours'
        verbose_name_plural = 'cours'

    def __str__(self):
        return f'{self.code} — {self.intitule}'

    def clean(self):
        if self.code:
            self.code = self.code.strip().upper()

    def get_absolute_url(self):
        return reverse('cours:detail', args=[self.pk])

    @property
    def est_actif(self):
        return self.statut == self.Statut.ACTIF
