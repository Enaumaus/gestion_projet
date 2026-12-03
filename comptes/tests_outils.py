"""Jeu de données commun aux tests : deux filières, deux enseignants, trois étudiants."""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from annonces.models import Annonce
from cours.models import Cours
from enseignants.models import Enseignant
from etudiants.models import Etudiant
from evaluations.models import Evaluation, Note
from filiere.models import Filiere
from inscriptions.models import Inscription

User = get_user_model()
MDP = 'Motdepasse-Test-1'


class PlateformeTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        def compte(username, **extra):
            return User.objects.create_user(username, f'{username}@test.tg', MDP,
                                            first_name=username.capitalize(), **extra)

        cls.admin = compte('admin', is_staff=True)
        cls.gl = Filiere.objects.create(code='GL', intitule='Génie logiciel')
        cls.rt = Filiere.objects.create(code='RT', intitule='Réseaux')

        cls.u_prof1, cls.u_prof2 = compte('prof1'), compte('prof2')
        cls.prof1 = Enseignant.objects.create(user=cls.u_prof1, matricule='E1', specialite='Dev')
        cls.prof2 = Enseignant.objects.create(user=cls.u_prof2, matricule='E2', specialite='Réseau')

        cls.cours_gl = Cours.objects.create(code='GL1', intitule='Python', filiere=cls.gl,
                                            enseignant=cls.prof1, volume_horaire=30)
        cls.cours_gl_inactif = Cours.objects.create(code='GL9', intitule='Ancien', filiere=cls.gl,
                                                    enseignant=cls.prof1, volume_horaire=10, statut='inactif')
        cls.cours_rt = Cours.objects.create(code='RT1', intitule='Réseaux', filiere=cls.rt,
                                            enseignant=cls.prof2, volume_horaire=30)

        cls.u_ama, cls.u_kodjo, cls.u_yao = compte('ama'), compte('kodjo'), compte('yao')
        cls.ama = Etudiant.objects.create(user=cls.u_ama, matricule='ET1', filiere=cls.gl)
        cls.kodjo = Etudiant.objects.create(user=cls.u_kodjo, matricule='ET2', filiere=cls.gl)
        cls.yao = Etudiant.objects.create(user=cls.u_yao, matricule='ET3', filiere=cls.rt)
        cls.u_attente = compte('attente')

        Inscription.objects.create(etudiant=cls.ama, cours=cls.cours_gl)
        Inscription.objects.create(etudiant=cls.kodjo, cours=cls.cours_gl)
        Inscription.objects.create(etudiant=cls.yao, cours=cls.cours_rt)

        cls.eval_gl = Evaluation.objects.create(cours=cls.cours_gl, type='devoir', intitule='Devoir GL')
        cls.eval_rt = Evaluation.objects.create(cours=cls.cours_rt, type='examen', intitule='Examen RT')
        cls.note_ama = Note.objects.create(evaluation=cls.eval_gl, etudiant=cls.ama, valeur=Decimal('15'))
        cls.note_kodjo = Note.objects.create(evaluation=cls.eval_gl, etudiant=cls.kodjo, valeur=Decimal('8'))
        cls.note_yao = Note.objects.create(evaluation=cls.eval_rt, etudiant=cls.yao, valeur=Decimal('12'))

        cls.annonce_tous = Annonce.objects.create(titre='Pour tous', contenu='...', cible='tous')
        cls.annonce_profs = Annonce.objects.create(titre='Pour les profs', contenu='...', cible='enseignants')
        cls.annonce_brouillon = Annonce.objects.create(titre='Brouillon', contenu='...', publiee=False)

    def connecter(self, user):
        self.client.force_login(user)
