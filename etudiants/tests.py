from django.contrib.auth import get_user_model
from django.urls import reverse

from comptes.tests_outils import MDP, PlateformeTestCase
from etudiants.models import Etudiant

User = get_user_model()


class EtudiantProfilTests(PlateformeTestCase):
    def donnees(self, **extra):
        return {'first_name': 'Esi', 'last_name': 'Dossou', 'email': 'esi@test.tg',
                'matricule': 'et9', 'filiere': self.gl.pk, 'date_inscription': '2026-10-01', **extra}

    def test_creation_avec_nouveau_compte(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('etudiants:ajouter'),
                             self.donnees(username='esi', password=MDP), follow=True)
        self.assertContains(r, 'Le profil étudiant de Esi Dossou a été créé.')
        e = Etudiant.objects.get(matricule='ET9')
        self.assertTrue(e.user.check_password(MDP))
        self.assertEqual(e.user.email, 'esi@test.tg')

    def test_rattachement_dun_compte_existant(self):
        self.connecter(self.admin)
        self.client.post(reverse('etudiants:ajouter'), self.donnees(compte_existant=self.u_attente.pk))
        self.assertEqual(Etudiant.objects.get(matricule='ET9').user, self.u_attente)
        # le compte apparaît désormais comme étudiant
        self.connecter(self.u_attente)
        self.assertTemplateUsed(self.client.get(reverse('tableau_de_bord')), 'comptes/tableau_de_bord_etudiant.html')

    def test_scenario_9_validations(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('etudiants:ajouter'), self.donnees(matricule='et1'))
        errors = r.context['form'].errors
        self.assertIn('Un étudiant utilise déjà ce matricule.', errors['matricule'])
        self.assertIn('username', errors)
        self.assertIn('password', errors)
        r = self.client.post(reverse('etudiants:ajouter'), self.donnees(username='ama', password=MDP))
        self.assertIn("Ce nom d'utilisateur est déjà pris.", r.context['form'].errors['username'])
        r = self.client.post(reverse('etudiants:ajouter'), self.donnees(username='x', password='123'))
        self.assertIn('password', r.context['form'].errors)

    def test_un_enseignant_ne_peut_pas_etre_etudiant(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('etudiants:ajouter'), self.donnees(compte_existant=self.u_prof1.pk))
        self.assertIn('compte_existant', r.context['form'].errors)  # absent de la liste proposée

    def test_suppression_conserve_le_compte(self):
        self.connecter(self.admin)
        self.client.post(reverse('etudiants:supprimer', args=[self.kodjo.pk]))
        self.assertFalse(Etudiant.objects.filter(pk=self.kodjo.pk).exists())
        self.assertTrue(User.objects.filter(pk=self.u_kodjo.pk).exists())
