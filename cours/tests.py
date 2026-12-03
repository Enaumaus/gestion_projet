from django.urls import reverse

from comptes.tests_outils import PlateformeTestCase
from cours.models import Cours
from inscriptions.models import Inscription


class CoursAccesTests(PlateformeTestCase):
    def test_scenario_1_etudiant_ne_voit_que_les_cours_actifs_de_sa_filiere(self):
        self.connecter(self.u_ama)
        r = self.client.get(reverse('cours:liste'))
        self.assertEqual(list(r.context['cours_list']), [self.cours_gl])
        self.assertNotContains(r, 'RT1')

    def test_scenario_1_tableau_de_bord_etudiant(self):
        self.connecter(self.u_ama)
        r = self.client.get(reverse('tableau_de_bord'))
        self.assertEqual(list(r.context['cours_filiere']), [self.cours_gl])
        self.assertEqual(r.context['enseignants'], [self.prof1])
        self.assertContains(r, 'Génie logiciel')

    def test_scenario_2_cours_dune_autre_filiere_par_url(self):
        self.connecter(self.u_ama)
        self.assertEqual(self.client.get(reverse('cours:detail', args=[self.cours_rt.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('cours:detail', args=[self.cours_gl.pk])).status_code, 200)

    def test_cours_inexistant_404(self):
        self.connecter(self.u_ama)
        self.assertEqual(self.client.get(reverse('cours:detail', args=[999])).status_code, 404)

    def test_scenario_3_enseignant_ne_voit_que_ses_cours(self):
        self.connecter(self.u_prof1)
        r = self.client.get(reverse('cours:liste'))
        self.assertEqual(set(r.context['cours_list']), {self.cours_gl, self.cours_gl_inactif})
        self.assertNotContains(r, 'RT1')

    def test_scenario_4_cours_dun_autre_enseignant_refuse(self):
        self.connecter(self.u_prof1)
        self.assertEqual(self.client.get(reverse('cours:detail', args=[self.cours_rt.pk])).status_code, 403)

    def test_seul_ladmin_cree_modifie_supprime(self):
        donnees = {'code': 'gl2', 'intitule': 'Django', 'filiere': self.gl.pk, 'enseignant': self.prof1.pk,
                   'volume_horaire': 40, 'statut': 'actif', 'description': ''}
        self.connecter(self.u_prof1)
        self.assertEqual(self.client.post(reverse('cours:ajouter'), donnees).status_code, 403)
        self.assertEqual(self.client.post(reverse('cours:modifier', args=[self.cours_gl.pk]), donnees).status_code, 403)
        self.assertEqual(self.client.post(reverse('cours:supprimer', args=[self.cours_gl.pk])).status_code, 403)
        self.connecter(self.admin)
        r = self.client.post(reverse('cours:ajouter'), donnees, follow=True)
        self.assertContains(r, 'a été créé')
        self.assertTrue(Cours.objects.filter(code='GL2').exists())  # code normalisé en majuscules

    def test_scenario_9_formulaire_cours_doublon_et_champs(self):
        self.connecter(self.admin)
        r = self.client.post(reverse('cours:ajouter'), {'code': 'gl1', 'intitule': '', 'volume_horaire': 0})
        form = r.context['form']
        self.assertIn('Un cours utilise déjà ce code.', form.errors['code'])
        for champ in ('intitule', 'filiere', 'enseignant'):
            self.assertIn(champ, form.errors)
        self.assertIn('volume_horaire', form.errors)

    def test_etudiant_sinscrit_a_un_cours_de_sa_filiere(self):
        nouveau = Cours.objects.create(code='GL3', intitule='Web', filiere=self.gl,
                                       enseignant=self.prof1, volume_horaire=20)
        self.connecter(self.u_ama)
        self.client.post(reverse('cours:s_inscrire', args=[nouveau.pk]))
        self.assertTrue(Inscription.objects.filter(etudiant=self.ama, cours=nouveau).exists())
        r = self.client.post(reverse('cours:s_inscrire', args=[nouveau.pk]), follow=True)
        self.assertContains(r, 'déjà inscrit')
        self.assertEqual(Inscription.objects.filter(etudiant=self.ama, cours=nouveau).count(), 1)

    def test_etudiant_ne_peut_pas_sinscrire_hors_filiere_par_url(self):
        self.connecter(self.u_ama)
        r = self.client.post(reverse('cours:s_inscrire', args=[self.cours_rt.pk]))
        self.assertEqual(r.status_code, 403)
        self.assertFalse(Inscription.objects.filter(etudiant=self.ama, cours=self.cours_rt).exists())
