from django.urls import reverse

from annonces.models import Annonce
from comptes.tests_outils import PlateformeTestCase


class AnnonceTests(PlateformeTestCase):
    def titres(self, user):
        self.connecter(user)
        return {a.titre for a in self.client.get(reverse('annonces:liste')).context['annonces']}

    def test_visibilite_selon_destinataires(self):
        self.assertEqual(self.titres(self.u_ama), {'Pour tous'})
        self.assertEqual(self.titres(self.u_prof1), {'Pour tous', 'Pour les profs'})
        self.assertEqual(self.titres(self.admin), {'Pour tous', 'Pour les profs', 'Brouillon'})

    def test_annonce_non_destinee_refusee_par_url(self):
        self.connecter(self.u_ama)
        self.assertEqual(self.client.get(reverse('annonces:detail', args=[self.annonce_profs.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('annonces:detail', args=[self.annonce_brouillon.pk])).status_code, 403)

    def test_publication_reservee_a_ladmin(self):
        donnees = {'titre': 'Info', 'contenu': 'Texte', 'cible': 'tous',
                   'date_publication': '2026-01-01T08:00', 'publiee': 'on'}
        self.connecter(self.u_prof1)
        self.assertEqual(self.client.post(reverse('annonces:ajouter'), donnees).status_code, 403)
        self.connecter(self.admin)
        self.client.post(reverse('annonces:ajouter'), donnees)
        self.assertEqual(Annonce.objects.get(titre='Info').auteur, self.admin)
