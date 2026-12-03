from django.core.exceptions import ValidationError
from django.db import models

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role


class InscriptionQuerySet(models.QuerySet):
    def visibles_pour(self, user):
        role = get_role(user)
        if role == ADMIN:
            return self
        if role == ENSEIGNANT:
            return self.filter(cours__enseignant=user.profil_enseignant)
        if role == ETUDIANT:
            return self.filter(etudiant=user.profil_etudiant)
        return self.none()


class Inscription(models.Model):
    etudiant = models.ForeignKey('etudiants.Etudiant', on_delete=models.CASCADE,
                                 related_name='inscriptions', verbose_name='étudiant')
    cours = models.ForeignKey('cours.Cours', on_delete=models.CASCADE,
                              related_name='inscriptions', verbose_name='cours')
    date_inscription = models.DateTimeField("date d'inscription", auto_now_add=True)

    objects = InscriptionQuerySet.as_manager()

    class Meta:
        ordering = ['-date_inscription']
        verbose_name = 'inscription'
        constraints = [
            models.UniqueConstraint(
                fields=['etudiant', 'cours'], name='inscription_unique',
                violation_error_message='Cet étudiant est déjà inscrit à ce cours.',
            ),
        ]

    def __str__(self):
        return f'{self.etudiant} → {self.cours.code}'

    def clean(self):
        if not (self.etudiant_id and self.cours_id):
            return
        if self.cours.filiere_id != self.etudiant.filiere_id:
            raise ValidationError({'cours': (
                f'Le cours {self.cours.code} appartient à la filière {self.cours.filiere.code}, '
                f"alors que l'étudiant est inscrit en {self.etudiant.filiere.code}."
            )})
        if not self.cours.est_actif:
            raise ValidationError({'cours': "Ce cours est inactif : aucune nouvelle inscription n'est possible."})
