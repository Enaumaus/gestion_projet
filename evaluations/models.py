from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role


class EvaluationQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(cours__enseignant=user.profil_enseignant)
        if role == ETUDIANT:
            return self.filter(cours__inscriptions__etudiant=user.profil_etudiant).distinct()
        return self.none()

    def gerables_par(self, user):
        """Évaluations dont l'utilisateur peut modifier le contenu et les notes."""
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(cours__enseignant=user.profil_enseignant)
        return self.none()


class Evaluation(models.Model):
    class Type(models.TextChoices):
        DEVOIR = 'devoir', 'Devoir'
        EXAMEN = 'examen', 'Examen'
        PROJET = 'projet', 'Projet'

    cours = models.ForeignKey('cours.Cours', on_delete=models.CASCADE,
                              related_name='evaluations', verbose_name='cours')
    type = models.CharField("type d'évaluation", max_length=10, choices=Type.choices)
    intitule = models.CharField('intitulé', max_length=150, help_text='Par exemple « Devoir 1 – Algorithmes ».')
    date = models.DateField('date', default=timezone.localdate)
    bareme = models.PositiveSmallIntegerField(
        'barème', default=20, validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text='Note maximale (20 par défaut).')
    date_creation = models.DateTimeField(auto_now_add=True)

    objects = EvaluationQuerySet.as_manager()

    class Meta:
        ordering = ['-date', '-pk']
        verbose_name = 'évaluation'

    def __str__(self):
        return f'{self.intitule} ({self.cours.code})'

    def get_absolute_url(self):
        return reverse('evaluations:detail', args=[self.pk])


class NoteQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(evaluation__cours__enseignant=user.profil_enseignant)
        if role == ETUDIANT:
            return self.filter(etudiant=user.profil_etudiant)
        return self.none()


class Note(models.Model):
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE,
                                   related_name='notes', verbose_name='évaluation')
    etudiant = models.ForeignKey('etudiants.Etudiant', on_delete=models.CASCADE,
                                 related_name='notes', verbose_name='étudiant')
    valeur = models.DecimalField('note', max_digits=5, decimal_places=2,
                                 validators=[MinValueValidator(0)])
    commentaire = models.CharField('commentaire', max_length=255, blank=True)
    date_saisie = models.DateTimeField('saisie le', auto_now=True)

    objects = NoteQuerySet.as_manager()

    class Meta:
        ordering = ['-evaluation__date']
        verbose_name = 'note'
        constraints = [
            models.UniqueConstraint(
                fields=['evaluation', 'etudiant'], name='note_unique',
                violation_error_message='Cet étudiant a déjà une note pour cette évaluation.',
            ),
        ]

    def __str__(self):
        return f'{self.etudiant} : {self.valeur}/{self.evaluation.bareme}'

    def clean(self):
        if self.evaluation_id and self.valeur is not None and self.valeur > self.evaluation.bareme:
            raise ValidationError({'valeur': f'La note doit être comprise entre 0 et {self.evaluation.bareme}.'})
        if self.evaluation_id and self.etudiant_id:
            inscrit = self.evaluation.cours.inscriptions.filter(etudiant_id=self.etudiant_id).exists()
            if not inscrit:
                raise ValidationError({'etudiant': "Cet étudiant n'est pas inscrit au cours de cette évaluation."})

    @property
    def sur_20(self):
        return float(self.valeur) * 20 / self.evaluation.bareme
