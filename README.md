# EduCampus — plateforme pédagogique


## Installation manuelle

```bash
git clone <url-de-votre-depot-gitlab>
cd gestion_yas_project
python -m venv .venv
.venv\Scripts\activate              # Windows (PowerShell)
# source .venv/bin/activate         # Linux / macOS
pip install -r requirements.txt
```

## Base de données

Par défaut : SQLite (`db.sqlite3`, créé automatiquement, non versionné).
Pour MySQL, installer `mysqlclient` puis remplacer `DATABASES` dans `gestion_yas/settings.py` :

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "educampus", "USER": "...", "PASSWORD": "...",
        "HOST": "127.0.0.1", "PORT": "3306",
    }
}
```

## Migrations, données de démonstration et lancement

```bash
python manage.py migrate
python manage.py charger_demo        # données de démonstration (relançable sans doublon)
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/ . `python manage.py charger_demo --reset` repart d'un jeu de données propre.

## Comptes de démonstration

Identifiants **de test uniquement**, créés par `charger_demo` (affichés aussi sur la page de connexion quand `DEBUG=True`).

| Profil | Identifiant | Mot de passe | Ce qu'il voit |
|---|---|---|---|
| Administrateur | `admin` | `Admin@2026` | Toute la gestion + administration Django |
| Enseignant | `k.mensah` | `Demo@2026` | Ses cours GL101 et GL102, leurs inscrits et évaluations |
| Enseignant | `e.lawson` | `Demo@2026` | Ses cours RT101 et RT102 |
| Étudiante (GL) | `a.koffi` | `Demo@2026` | Cours GL, ses inscriptions, ses notes |
| Étudiant (RT) | `y.agbeko` | `Demo@2026` | Cours RT, ses inscriptions, ses notes |
| Compte sans profil | `n.attente` | `Demo@2026` | Page « compte en attente » |

Autres comptes : `a.folly` (enseignante), `k.amegah`, `e.dossou`, `m.tchalla`, `s.adjovi` (étudiants), même mot de passe.

## Tests

```bash
python manage.py test       
```

## Fonctionnalités

| Module | Application | Contenu |
|---|---|---|
| Authentification | `comptes` | Connexion unique, inscription, déconnexion POST, tableau de bord par profil, profil, rôles et contrôles d'accès |
| Filières | `filiere` | CRUD, recherche, filtre par statut, suppression protégée |
| Cours | `cours` | CRUD (admin), une filière et un enseignant responsable, filtres, inscription d'un étudiant à un cours de sa filière |
| Étudiants | `etudiants` | Profil lié à un compte Django (nouveau ou existant), une filière, matricule unique |
| Enseignants | `enseignants` | Profil lié à un compte, matricule, spécialité, téléphone facultatif |
| Inscriptions | `inscriptions` | Étudiant ↔ cours, même filière obligatoire, pas de doublon |
| Évaluations et notes | `evaluations` | Devoir, examen, projet ; saisie des notes par l'enseignant du cours ; barème vérifié |
| Annonces | `annonces` | Publication par l'administration, ciblage (tous, étudiants, enseignants), brouillons, épinglage |

Le dossier `gestion_etablissement/` contient le TP de POO Python (CSC 242), indépendant du site.

## Documentation

- `docs/RAPPORT.md` : architecture, modèles et relations, rôles, règles d'accès, tests.
- `captures/` : interfaces principales et scénarios d'accès (bureau, tablette, téléphone).
