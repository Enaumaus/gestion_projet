from django.urls import reverse

from comptes.tests_outils import PlateformeTestCase
from filiere.models import Filiere


class FiliereTests(PlateformeTestCase):
    def test_crud_et_recherche(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('filiere:ajouter'),
                             {'code': 'miage', 'intitule': 'MIAGE', 'statut': 'active'}, follow=True)
        self.assertContains(r, 'a été créée')
        f = Filiere.objects.get(code='MIAGE')
        r = self.client.get(reverse('filiere:liste'), {'q': 'miage'})
        self.assertEqual(list(r.context['filieres']), [f])
        r = self.client.get(reverse('filiere:liste'), {'statut': 'inactive'})
        self.assertEqual(list(r.context['filieres']), [])
        self.client.post(reverse('filiere:modifier', args=[f.pk]),
                         {'code': 'MIAGE', 'intitule': 'Informatique de gestion', 'statut': 'inactive'})
        f.refresh_from_db()
        self.assertEqual(f.statut, 'inactive')
        self.client.post(reverse('filiere:supprimer', args=[f.pk]))
        self.assertFalse(Filiere.objects.filter(pk=f.pk).exists())

    def test_scenario_9_doublon_et_champs_obligatoires(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('filiere:ajouter'), {'code': 'gl', 'intitule': ''})
        self.assertIn('Une filière utilise déjà ce code.', r.context['form'].errors['code'])
        self.assertIn('intitule', r.context['form'].errors)

    def test_suppression_bloquee_si_cours_ou_etudiants(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('filiere:supprimer', args=[self.gl.pk]), follow=True)
        self.assertContains(r, 'contient encore des cours ou des étudiants')
        self.assertTrue(Filiere.objects.filter(pk=self.gl.pk).exists())
