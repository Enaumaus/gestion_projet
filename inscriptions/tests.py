from django.core.exceptions import ValidationError
from django.urls import reverse

from comptes.tests_outils import PlateformeTestCase
from cours.models import Cours
from inscriptions.models import Inscription


class InscriptionTests(PlateformeTestCase):
    def test_cours_hors_filiere_refuse_par_le_modele(self):
        with self.assertRaises(ValidationError) as ctx:
            Inscription(etudiant=self.ama, cours=self.cours_rt).full_clean()
        self.assertIn('appartient à la filière RT', str(ctx.exception))

    def test_cours_inactif_refuse(self):
        with self.assertRaises(ValidationError):
            Inscription(etudiant=self.ama, cours=self.cours_gl_inactif).full_clean()

    def test_admin_inscription_valide_doublon_et_hors_filiere(self):
        self.connecter(self.admin)
        nouveau = Cours.objects.create(code='GL3', intitule='Web', filiere=self.gl,
                                       enseignant=self.prof1, volume_horaire=20)
        r = self.client.post(reverse('inscriptions:ajouter'), {'etudiant': self.ama.pk, 'cours': nouveau.pk}, follow=True)
        self.assertContains(r, 'est inscrit(e) au cours GL3')
        r = self.client.post(reverse('inscriptions:ajouter'), {'etudiant': self.ama.pk, 'cours': nouveau.pk})
        self.assertContains(r, 'Cet étudiant est déjà inscrit à ce cours.')
        r = self.client.post(reverse('inscriptions:ajouter'), {'etudiant': self.ama.pk, 'cours': self.cours_rt.pk})
        self.assertContains(r, 'appartient à la filière RT')
        self.assertEqual(Inscription.objects.filter(etudiant=self.ama).count(), 2)

    def test_listes_filtrees_par_profil(self):
        self.connecter(self.u_ama)
        r = self.client.get(reverse('inscriptions:liste'))
        self.assertEqual({i.etudiant for i in r.context['inscriptions']}, {self.ama})
        self.connecter(self.u_prof2)
        r = self.client.get(reverse('inscriptions:liste'))
        self.assertEqual({i.cours for i in r.context['inscriptions']}, {self.cours_rt})

    def test_seul_ladmin_annule_une_inscription(self):
        ins = Inscription.objects.get(etudiant=self.ama, cours=self.cours_gl)
        url = reverse('inscriptions:supprimer', args=[ins.pk])
        for user in (self.u_ama, self.u_prof1):
            self.connecter(user)
            self.assertEqual(self.client.post(url).status_code, 403)
        self.connecter(self.admin)
        self.client.post(url)
        self.assertFalse(Inscription.objects.filter(pk=ins.pk).exists())
