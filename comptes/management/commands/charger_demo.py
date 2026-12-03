"""Charge un jeu de données de démonstration complet.

    python manage.py charger_demo           # ajoute les données manquantes
    python manage.py charger_demo --reset   # vide d'abord les données pédagogiques

Identifiants de TEST uniquement (voir README) : jamais de mots de passe réels.
"""
import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from annonces.models import Annonce
from cours.models import Cours
from enseignants.models import Enseignant
from etudiants.models import Etudiant
from evaluations.models import Evaluation, Note
from filiere.models import Filiere
from inscriptions.models import Inscription

User = get_user_model()
MDP_ADMIN = 'Admin@2026'
MDP_DEMO = 'Demo@2026'

FILIERES = [
    ('GL', 'Génie logiciel', 'Conception, développement et maintenance d’applications.'),
    ('RT', 'Réseaux et télécommunications', 'Administration des réseaux, sécurité et systèmes.'),
    ('MIAGE', 'Informatique appliquée à la gestion', 'Systèmes d’information au service des organisations.'),
]
ENSEIGNANTS = [
    ('k.mensah', 'Kossi', 'Mensah', 'ENS-001', 'Génie logiciel', '+228 90 11 22 33'),
    ('a.folly', 'Afi', 'Folly', 'ENS-002', 'Bases de données', '+228 91 44 55 66'),
    ('e.lawson', 'Edem', 'Lawson', 'ENS-003', 'Réseaux et sécurité', ''),
]
COURS = [
    ('GL101', 'Programmation Python', 'GL', 'k.mensah', 45, 'Bases du langage, programmation orientée objet, modules.'),
    ('GL102', 'Développement web avec Django', 'GL', 'k.mensah', 60, 'Applications, vues, templates, authentification.'),
    ('GL103', 'Bases de données relationnelles', 'GL', 'a.folly', 40, 'Modélisation, SQL, normalisation.'),
    ('RT101', 'Fondamentaux des réseaux', 'RT', 'e.lawson', 45, 'Modèle OSI, adressage IP, routage.'),
    ('RT102', 'Sécurité des systèmes', 'RT', 'e.lawson', 35, 'Menaces, chiffrement, durcissement.'),
    ('MI101', 'Systèmes d’information', 'MIAGE', 'a.folly', 30, 'Processus métier et architecture des SI.'),
]
ETUDIANTS = [
    ('a.koffi', 'Ama', 'Koffi', 'ET2026-001', 'GL', ['GL101', 'GL102', 'GL103']),
    ('k.amegah', 'Kodjo', 'Amegah', 'ET2026-002', 'GL', ['GL101', 'GL102']),
    ('e.dossou', 'Esi', 'Dossou', 'ET2026-003', 'GL', ['GL102', 'GL103']),
    ('y.agbeko', 'Yao', 'Agbeko', 'ET2026-004', 'RT', ['RT101', 'RT102']),
    ('m.tchalla', 'Mawuli', 'Tchalla', 'ET2026-005', 'RT', ['RT101']),
    ('s.adjovi', 'Sena', 'Adjovi', 'ET2026-006', 'MIAGE', ['MI101']),
]
EVALUATIONS = [  # (cours, type, intitulé, jours avant aujourd'hui, notes par username)
    ('GL101', 'devoir', 'Devoir 1 – Classes et objets', 30, {'a.koffi': 15, 'k.amegah': 8.5}),
    ('GL101', 'examen', 'Examen de mi-parcours', 10, {'a.koffi': 17.5, 'k.amegah': 11}),
    ('GL102', 'projet', 'Projet – Espace Étudiant', 5, {'a.koffi': 16, 'k.amegah': 12.5, 'e.dossou': 14}),
    ('GL103', 'devoir', 'Devoir 1 – Modélisation', 12, {'a.koffi': 13, 'e.dossou': 9}),
    ('RT101', 'examen', 'Examen – Adressage IP', 8, {'y.agbeko': 14.5, 'm.tchalla': 7.75}),
    ('RT102', 'devoir', 'Devoir 1 – Chiffrement', 2, {}),
]
ANNONCES = [
    ('Rentrée du second semestre', 'Les cours du second semestre débutent lundi à 8 h. '
     'Consultez la liste de vos cours dans votre espace et inscrivez-vous avant vendredi.', 'tous', True),
    ('Dépôt des projets Django', 'Les projets du cours GL102 sont à pousser sur votre dépôt GitLab '
     'avant la date communiquée en séance. Pensez au README et aux captures.', 'etudiants', False),
    ('Saisie des notes de mi-parcours', 'Merci de saisir les notes des examens de mi-parcours '
     'avant la fin de la semaine prochaine.', 'enseignants', False),
]


class Command(BaseCommand):
    help = 'Charge des données de démonstration (filières, cours, profils, notes, annonces).'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Supprime les données pédagogiques existantes.')

    def _compte(self, username, prenom, nom, mdp=MDP_DEMO, **extra):
        user, cree = User.objects.get_or_create(username=username, defaults={
            'first_name': prenom, 'last_name': nom, 'email': f'{username}@educampus.test', **extra})
        if cree:
            user.set_password(mdp)
            user.save()
        return user

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            for modele in (Note, Evaluation, Inscription, Cours, Etudiant, Enseignant, Filiere, Annonce):
                modele.objects.all().delete()
            User.objects.filter(email__endswith='@educampus.test').delete()
            self.stdout.write('Données pédagogiques supprimées.')

        admin = self._compte('admin', 'Adjo', 'Administration', MDP_ADMIN, is_staff=True, is_superuser=True)

        filieres = {}
        for code, intitule, description in FILIERES:
            filieres[code], _ = Filiere.objects.get_or_create(
                code=code, defaults={'intitule': intitule, 'description': description})

        enseignants = {}
        for username, prenom, nom, matricule, specialite, tel in ENSEIGNANTS:
            user = self._compte(username, prenom, nom)
            enseignants[username], _ = Enseignant.objects.get_or_create(
                user=user, defaults={'matricule': matricule, 'specialite': specialite, 'telephone': tel})

        cours = {}
        for code, intitule, filiere, ens, volume, description in COURS:
            cours[code], _ = Cours.objects.get_or_create(code=code, defaults={
                'intitule': intitule, 'filiere': filieres[filiere], 'enseignant': enseignants[ens],
                'volume_horaire': volume, 'description': description})

        etudiants = {}
        for username, prenom, nom, matricule, filiere, liste_cours in ETUDIANTS:
            user = self._compte(username, prenom, nom)
            etudiants[username], _ = Etudiant.objects.get_or_create(
                user=user, defaults={'matricule': matricule, 'filiere': filieres[filiere],
                                     'date_inscription': datetime.date(2025, 10, 6)})
            for code in liste_cours:
                Inscription.objects.get_or_create(etudiant=etudiants[username], cours=cours[code])

        aujourd_hui = timezone.localdate()
        for code, type_, intitule, jours, notes in EVALUATIONS:
            ev, _ = Evaluation.objects.get_or_create(
                cours=cours[code], intitule=intitule,
                defaults={'type': type_, 'date': aujourd_hui - datetime.timedelta(days=jours)})
            for username, valeur in notes.items():
                Note.objects.get_or_create(evaluation=ev, etudiant=etudiants[username],
                                           defaults={'valeur': Decimal(str(valeur))})

        for i, (titre, contenu, cible, epinglee) in enumerate(ANNONCES):
            Annonce.objects.get_or_create(titre=titre, defaults={
                'contenu': contenu, 'cible': cible, 'epinglee': epinglee, 'auteur': admin,
                'date_publication': timezone.now() - datetime.timedelta(days=i * 2)})

        # un compte « en attente », créé comme via la page d'inscription
        self._compte('n.attente', 'Nadia', 'Attente')

        self.stdout.write(self.style.SUCCESS(
            f'Démo prête : {Filiere.objects.count()} filières, {Cours.objects.count()} cours, '
            f'{Enseignant.objects.count()} enseignants, {Etudiant.objects.count()} étudiants, '
            f'{Note.objects.count()} notes.'))
        self.stdout.write(f'  admin / {MDP_ADMIN}   ·   autres comptes : mot de passe {MDP_DEMO}')
