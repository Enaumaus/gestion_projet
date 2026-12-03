from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, VISITEUR, get_role


class AnnonceQuerySet(models.QuerySet):
    def publiees(self):
        return self.filter(publiee=True, date_publication__lte=timezone.now())

    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == VISITEUR:
            return self.none()
        cibles = [Annonce.Cible.TOUS]
        if role == ETUDIANT:
            cibles.append(Annonce.Cible.ETUDIANTS)
        elif role == ENSEIGNANT:
            cibles.append(Annonce.Cible.ENSEIGNANTS)
        return self.publiees().filter(cible__in=cibles)


class Annonce(models.Model):
    class Cible(models.TextChoices):
        TOUS = 'tous', 'Tout le monde'
        ETUDIANTS = 'etudiants', 'Étudiants'
        ENSEIGNANTS = 'enseignants', 'Enseignants'

    titre = models.CharField('titre', max_length=160)
    contenu = models.TextField('contenu')
    cible = models.CharField('destinataires', max_length=12, choices=Cible.choices, default=Cible.TOUS)
    epinglee = models.BooleanField('épinglée en haut de liste', default=False)
    publiee = models.BooleanField('publiée', default=True,
                                  help_text='Décochez pour garder l’annonce en brouillon.')
    date_publication = models.DateTimeField('date de publication', default=timezone.now)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                               null=True, blank=True, related_name='annonces')
    date_modification = models.DateTimeField(auto_now=True)

    objects = AnnonceQuerySet.as_manager()

    class Meta:
        ordering = ['-epinglee', '-date_publication']
        verbose_name = 'annonce'

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse('annonces:detail', args=[self.pk])
