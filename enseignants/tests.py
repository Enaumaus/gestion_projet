from django.urls import reverse

from comptes.tests_outils import MDP, PlateformeTestCase
from enseignants.models import Enseignant


class EnseignantTests(PlateformeTestCase):
    def test_creation_et_telephone_invalide(self):
        self.connecter(self.admin)
        base = {'username': 'prof3', 'password': MDP, 'first_name': 'Edem', 'last_name': 'Lawson',
                'email': 'e@test.tg', 'matricule': 'E3', 'specialite': 'Sécurité'}
        r = self.client.post(reverse('enseignants:ajouter'), {**base, 'telephone': 'abc'})
        self.assertIn('telephone', r.context['form'].errors)
        self.client.post(reverse('enseignants:ajouter'), {**base, 'telephone': '+228 90 00 00 00'})
        self.assertTrue(Enseignant.objects.filter(matricule='E3').exists())

    def test_suppression_bloquee_si_responsable_de_cours(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('enseignants:supprimer', args=[self.prof1.pk]), follow=True)
        self.assertContains(r, 'Cet enseignant est responsable de cours.')
        self.assertTrue(Enseignant.objects.filter(pk=self.prof1.pk).exists())

    def test_liste_reservee_a_ladmin(self):
        self.connecter(self.u_prof1)
        self.assertEqual(self.client.get(reverse('enseignants:liste')).status_code, 403)
