from decimal import Decimal

from django.core.exceptions import ValidationError
from django.urls import reverse

from comptes.tests_outils import PlateformeTestCase
from evaluations.models import Evaluation, Note


class NotesEtudiantTests(PlateformeTestCase):
    def test_scenario_5_etudiant_ne_voit_que_ses_notes(self):
        self.connecter(self.u_ama)
        r = self.client.get(reverse('evaluations:mes_notes'))
        notes = [n for bloc in r.context['synthese'] for n in bloc['notes']]
        self.assertEqual(notes, [self.note_ama])
        self.assertNotContains(r, 'Kodjo')

    def test_scenario_5_aucune_porte_derobee(self):
        self.connecter(self.u_ama)
        for url in (reverse('evaluations:liste'), reverse('evaluations:detail', args=[self.eval_gl.pk]),
                    reverse('evaluations:saisie_notes', args=[self.eval_gl.pk]),
                    reverse('etudiants:detail', args=[self.kodjo.pk]), reverse('etudiants:liste')):
            self.assertEqual(self.client.get(url).status_code, 403, url)
        # il peut consulter sa propre fiche
        self.assertEqual(self.client.get(reverse('etudiants:detail', args=[self.ama.pk])).status_code, 200)

    def test_etudiant_ne_peut_pas_modifier_une_note(self):
        self.connecter(self.u_ama)
        r = self.client.post(reverse('evaluations:saisie_notes', args=[self.eval_gl.pk]),
                             {f'note_{self.ama.pk}': '20'})
        self.assertEqual(r.status_code, 403)
        self.note_ama.refresh_from_db()
        self.assertEqual(self.note_ama.valeur, Decimal('15'))


class NotesEnseignantTests(PlateformeTestCase):
    def test_scenario_6_enseignant_saisit_les_notes_de_son_cours(self):
        self.connecter(self.u_prof1)
        r = self.client.post(reverse('evaluations:saisie_notes', args=[self.eval_gl.pk]), {
            f'note_{self.ama.pk}': '17.5', f'commentaire_{self.ama.pk}': 'Très bien',
            f'note_{self.kodjo.pk}': ''}, follow=True)
        self.assertContains(r, '1 note(s) enregistrée(s). 1 note(s) effacée(s).')
        self.note_ama.refresh_from_db()
        self.assertEqual((self.note_ama.valeur, self.note_ama.commentaire), (Decimal('17.5'), 'Très bien'))
        self.assertFalse(Note.objects.filter(pk=self.note_kodjo.pk).exists())

    def test_scenario_6_enseignant_refuse_sur_le_cours_dun_autre(self):
        self.connecter(self.u_prof1)
        url = reverse('evaluations:saisie_notes', args=[self.eval_rt.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {f'note_{self.yao.pk}': '20'}).status_code, 403)
        self.note_yao.refresh_from_db()
        self.assertEqual(self.note_yao.valeur, Decimal('12'))
        for nom in ('detail', 'modifier', 'supprimer'):
            self.assertEqual(self.client.get(reverse(f'evaluations:{nom}', args=[self.eval_rt.pk])).status_code, 403)

    def test_scenario_6_creation_devaluation_limitee_a_ses_cours(self):
        self.connecter(self.u_prof1)
        r = self.client.post(reverse('evaluations:ajouter'), {
            'cours': self.cours_rt.pk, 'type': 'devoir', 'intitule': 'Pirate', 'date': '2026-11-20', 'bareme': 20})
        self.assertIn('cours', r.context['form'].errors)
        self.assertFalse(Evaluation.objects.filter(intitule='Pirate').exists())
        self.client.post(reverse('evaluations:ajouter'), {
            'cours': self.cours_gl.pk, 'type': 'projet', 'intitule': 'Projet', 'date': '2026-11-20', 'bareme': 20})
        self.assertTrue(Evaluation.objects.filter(intitule='Projet', cours=self.cours_gl).exists())

    def test_liste_des_evaluations_filtree(self):
        self.connecter(self.u_prof1)
        r = self.client.get(reverse('evaluations:liste'))
        self.assertEqual(list(r.context['evaluations']), [self.eval_gl])

    def test_scenario_9_note_hors_bareme_refusee(self):
        self.connecter(self.u_prof1)
        r = self.client.post(reverse('evaluations:saisie_notes', args=[self.eval_gl.pk]),
                             {f'note_{self.ama.pk}': '21', f'note_{self.kodjo.pk}': '-1'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'La note ne peut pas dépasser 20.')
        self.assertContains(r, 'La note ne peut pas être négative.')
        self.note_ama.refresh_from_db()
        self.assertEqual(self.note_ama.valeur, Decimal('15'))

    def test_enseignant_voit_seulement_les_inscrits_de_ses_cours(self):
        self.connecter(self.u_prof1)
        r = self.client.get(reverse('etudiants:liste'))
        self.assertEqual(set(r.context['etudiants']), {self.ama, self.kodjo})
        self.assertEqual(self.client.get(reverse('etudiants:detail', args=[self.yao.pk])).status_code, 403)


class NoteModeleTests(PlateformeTestCase):
    def test_bareme_et_inscription_verifies_par_le_modele(self):
        with self.assertRaises(ValidationError):
            Note(evaluation=self.eval_gl, etudiant=self.kodjo, valeur=Decimal('25')).full_clean()
        with self.assertRaises(ValidationError):  # Yao n'est pas inscrit au cours GL
            Note(evaluation=self.eval_gl, etudiant=self.yao, valeur=Decimal('10')).full_clean()

    def test_note_en_double_refusee(self):
        with self.assertRaises(ValidationError) as ctx:
            Note(evaluation=self.eval_gl, etudiant=self.ama, valeur=Decimal('10')).full_clean()
        self.assertIn('déjà une note', str(ctx.exception))

    def test_moyenne_ramenee_sur_20(self):
        ev = Evaluation.objects.create(cours=self.cours_gl, type='projet', intitule='P', bareme=40)
        Note.objects.create(evaluation=ev, etudiant=self.ama, valeur=Decimal('30'))
        self.assertAlmostEqual(self.ama.moyenne_generale(), (15 + 15) / 2)
