from django.db import models
from django.urls import reverse


class Filiere(models.Model):
    class Statut(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    code = models.CharField('code', max_length=20, unique=True,
                            help_text='Code court et unique, par exemple GL ou RT.',
                            error_messages={'unique': 'Une filière utilise déjà ce code.'})
    intitule = models.CharField('intitulé', max_length=150)
    description = models.TextField('description', blank=True)
    statut = models.CharField('statut', max_length=10, choices=Statut.choices, default=Statut.ACTIVE)
    date_creation = models.DateTimeField('créée le', auto_now_add=True)

    class Meta:
        ordering = ['code']
        verbose_name = 'filière'
        verbose_name_plural = 'filières'

    def __str__(self):
        return f'{self.code} — {self.intitule}'

    def clean(self):
        if self.code:
            self.code = self.code.strip().upper()

    def get_absolute_url(self):
        return reverse('filiere:detail', args=[self.pk])

    @property
    def est_active(self):
        return self.statut == self.Statut.ACTIVE
