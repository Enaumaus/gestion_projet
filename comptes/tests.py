from django.contrib.auth import get_user_model
from django.urls import reverse

from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, SANS_PROFIL, get_role

from .tests_outils import MDP, PlateformeTestCase

User = get_user_model()

URLS_PRIVEES = [
    'tableau_de_bord', 'profil', 'annonces:liste', 'cours:liste', 'etudiants:liste', 'inscriptions:liste',
    'evaluations:liste', 'evaluations:mes_notes', 'filiere:liste', 'enseignants:liste',
    'filiere:ajouter', 'cours:ajouter', 'etudiants:ajouter', 'enseignants:ajouter',
    'inscriptions:ajouter', 'evaluations:ajouter', 'annonces:ajouter',
]


class AuthentificationTests(PlateformeTestCase):
    """Système du guide IT211, réutilisé pour tous les profils."""

    def test_pages_publiques(self):
        for nom in ('accueil', 'connexion', 'inscription'):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200)

    def test_scenario_8_page_privee_sans_connexion_redirige(self):
        for nom in URLS_PRIVEES:
            url = reverse(nom)
            r = self.client.get(url)
            self.assertRedirects(r, f"{reverse('connexion')}?next={url}", msg_prefix=nom)
        url = reverse('cours:detail', args=[self.cours_gl.pk])
        self.assertRedirects(self.client.get(url), f"{reverse('connexion')}?next={url}")

    def test_meme_page_de_connexion_pour_tous_les_profils(self):
        for user in (self.admin, self.u_prof1, self.u_ama):
            r = self.client.post(reverse('connexion'), {'username': user.username, 'password': MDP})
            self.assertRedirects(r, reverse('tableau_de_bord'))
            self.client.post(reverse('deconnexion'))

    def test_tableau_de_bord_adapte_au_profil(self):
        attendus = [(self.admin, 'comptes/tableau_de_bord_admin.html'),
                    (self.u_prof1, 'comptes/tableau_de_bord_enseignant.html'),
                    (self.u_ama, 'comptes/tableau_de_bord_etudiant.html'),
                    (self.u_attente, 'comptes/tableau_de_bord_attente.html')]
        for user, template in attendus:
            self.connecter(user)
            self.assertTemplateUsed(self.client.get(reverse('tableau_de_bord')), template)

    def test_detection_des_roles(self):
        self.assertEqual(get_role(User.objects.get(pk=self.admin.pk)), ADMIN)
        self.assertEqual(get_role(User.objects.get(pk=self.u_prof1.pk)), ENSEIGNANT)
        self.assertEqual(get_role(User.objects.get(pk=self.u_ama.pk)), ETUDIANT)
        self.assertEqual(get_role(User.objects.get(pk=self.u_attente.pk)), SANS_PROFIL)

    def test_mauvais_identifiants(self):
        r = self.client.post(reverse('connexion'), {'username': 'ama', 'password': 'faux'})
        self.assertContains(r, "Nom d'utilisateur ou mot de passe incorrect")

    def test_inscription_publique_cree_un_compte_sans_profil(self):
        r = self.client.post(reverse('inscription'), {
            'username': 'nouveau', 'first_name': 'Nou', 'last_name': 'Veau', 'email': 'n@test.tg',
            'password1': MDP, 'password2': MDP})
        self.assertRedirects(r, reverse('tableau_de_bord'))
        self.assertContains(self.client.get(reverse('tableau_de_bord')), 'Compte en attente')

    def test_inscription_email_deja_utilise(self):
        r = self.client.post(reverse('inscription'), {
            'username': 'autre', 'first_name': 'A', 'last_name': 'B', 'email': 'ama@test.tg',
            'password1': MDP, 'password2': MDP})
        self.assertContains(r, 'Un compte utilise déjà cette adresse email.')

    def test_deconnexion_en_post_uniquement(self):
        self.connecter(self.u_ama)
        self.client.get(reverse('deconnexion'))
        self.assertEqual(self.client.get(reverse('tableau_de_bord')).status_code, 200)
        self.assertRedirects(self.client.post(reverse('deconnexion')), reverse('accueil'))
        self.assertEqual(self.client.get(reverse('tableau_de_bord')).status_code, 302)

    def test_compte_sans_profil_na_acces_a_rien_dacademique(self):
        self.connecter(self.u_attente)
        for nom in ('cours:liste', 'inscriptions:liste', 'evaluations:mes_notes', 'etudiants:liste'):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 403, nom)


class TableauAdminTests(PlateformeTestCase):
    def test_scenario_7_indicateurs_admin(self):
        self.connecter(self.admin)
        ctx = self.client.get(reverse('tableau_de_bord')).context
        self.assertEqual(ctx['indicateurs']['etudiants'], 3)
        self.assertEqual(ctx['indicateurs']['filieres'], 2)
        self.assertEqual(ctx['indicateurs']['cours'], 3)
        self.assertEqual(ctx['indicateurs']['enseignants'], 2)

    def test_scenario_7_pages_de_gestion_reservees_a_ladmin(self):
        pages = ['filiere:liste', 'filiere:ajouter', 'enseignants:liste', 'enseignants:ajouter',
                 'etudiants:ajouter', 'cours:ajouter', 'inscriptions:ajouter', 'annonces:ajouter']
        self.connecter(self.admin)
        for nom in pages:
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200, nom)
        for user in (self.u_prof1, self.u_ama):
            self.connecter(user)
            for nom in pages:
                self.assertEqual(self.client.get(reverse(nom)).status_code, 403, f'{user} {nom}')
