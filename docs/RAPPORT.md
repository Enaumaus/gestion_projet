# Rapport — Plateforme pédagogique EduCampus

**Cours :** IT 211, Développement web avec Django · **Projet :** `gestion_yas`, poursuite du mini-projet « Espace Étudiant »

## 1. Architecture

Le projet garde l'application `comptes` du guide IT211 : même page de connexion (`LoginView`), même inscription
(`UserCreationForm`, complétée par le nom et l'email), déconnexion en POST et `LOGIN_URL = 'connexion'`.
Aucun second système de connexion n'a été créé. Sept applications ont été ajoutées, une par module du sujet.

```
gestion_yas/       réglages, URL racine
comptes/           authentification, rôles (roles.py), contrôles d'accès (acces.py),
                   tableaux de bord, données de démo, icônes, CSS/JS communs
filiere/  cours/  etudiants/  enseignants/  inscriptions/  evaluations/  annonces/
templates/         gabarits communs : layouts (public, application), formulaires, 403, 404
```

**Interface.** Un seul fichier CSS sans framework : barre latérale adaptée au profil, en-tête, contenu, tableaux
qui deviennent des fiches sur téléphone. Les icônes sont des SVG inline et aucune bibliothèque JavaScript n'est utilisée.
Couleurs « tableau noir » (vert sombre) et accent safran réservé aux repères (élément actif, notes) ;
police Atkinson Hyperlegible pour la lisibilité.
États visuels : liste vide, succès, erreur, accès refusé (page 403), bouton « en cours » à l'envoi d'un formulaire,
confirmation avant suppression.

## 2. Modèles et relations

```mermaid
erDiagram
    User ||--o| Etudiant : "profil_etudiant"
    User ||--o| Enseignant : "profil_enseignant"
    Filiere ||--o{ Etudiant : "enrôle"
    Filiere ||--o{ Cours : "propose"
    Enseignant ||--o{ Cours : "responsable de"
    Etudiant ||--o{ Inscription : ""
    Cours ||--o{ Inscription : ""
    Cours ||--o{ Evaluation : ""
    Evaluation ||--o{ Note : ""
    Etudiant ||--o{ Note : ""
    User ||--o{ Annonce : "auteur"
```

| Modèle | Champs principaux | Contraintes |
|---|---|---|
| `Filiere` | code, intitulé, description, statut | code unique, mis en majuscules |
| `Enseignant` | user (1–1), matricule, spécialité, téléphone | matricule unique ; téléphone validé ; un compte ne peut pas être aussi étudiant |
| `Etudiant` | user (1–1), matricule, filière (FK), date d'inscription | une seule filière ; matricule unique ; nom, prénom et email lus sur le compte |
| `Cours` | code, intitulé, description, filière (FK), enseignant (FK), volume horaire, statut | une filière, un enseignant ; volume 1 à 500 h |
| `Inscription` | étudiant (FK), cours (FK), date | couple unique ; cours de la filière de l'étudiant ; cours actif |
| `Evaluation` | cours (FK), type (devoir, examen, projet), intitulé, date, barème (20 par défaut) | barème 1 à 100 |
| `Note` | évaluation (FK), étudiant (FK), valeur, commentaire | une note par étudiant et par évaluation ; 0 ≤ note ≤ barème ; étudiant inscrit au cours |
| `Annonce` | titre, contenu, destinataires, publiée, épinglée, date de publication, auteur | brouillon ou date future = invisible |

Suppressions : une filière ou un enseignant encore référencés par des cours ou des étudiants sont **protégés**
(`on_delete=PROTECT`, message explicite). Supprimer un cours supprime ses inscriptions, évaluations et notes
(l'écran de confirmation l'annonce). Supprimer un profil conserve le compte de connexion.

## 3. Rôles

Le profil est déduit du compte dans `comptes/roles.py` (`get_role`) :

| Profil | Détection |
|---|---|
| Administrateur | `is_staff` ou `is_superuser` |
| Enseignant | le compte a un `profil_enseignant` |
| Étudiant | le compte a un `profil_etudiant` |
| Compte en attente | compte créé par l'inscription publique, pas encore rattaché : il ne voit que les annonces générales |
| Visiteur | non connecté : pages publiques uniquement |

Après connexion, `LOGIN_REDIRECT_URL` mène à `/comptes/tableau-de-bord/`, qui affiche le tableau de bord du profil.

## 4. Règles d'accès (côté serveur)

Deux mécanismes, dans `comptes/acces.py`, sont utilisés par **toutes** les vues :

1. **Accès à une page** : `RoleRequisMixin` / `role_requis(...)`. Un visiteur est redirigé vers la connexion
   (avec `?next=`) ; un profil non autorisé reçoit une page 403.
2. **Périmètre des données** : chaque modèle expose `objects.visibles_pour(user)`, qui filtre la requête SQL
   selon le profil. Les listes l'utilisent, et `PerimetreMixin` / `objet_dans_perimetre` vérifient qu'un
   objet demandé par son identifiant dans l'URL en fait partie (sinon 403, ou 404 s'il n'existe pas).
   Modifier l'URL ne permet donc pas de contourner les règles.

| Donnée | Administrateur | Enseignant | Étudiant |
|---|---|---|---|
| Filières, enseignants | gestion complète | — | — |
| Cours | tous, gestion complète | ses cours (lecture) | cours actifs de sa filière (lecture) ; s'inscrire |
| Étudiants | tous, gestion complète | inscrits à ses cours | sa propre fiche |
| Inscriptions | toutes, création et annulation | celles de ses cours | les siennes |
| Évaluations et notes | toutes | celles de ses cours : création, modification, saisie | ses propres notes (lecture) |
| Annonces | toutes, y compris les brouillons ; gestion | publiées pour « tous » ou « enseignants » | publiées pour « tous » ou « étudiants » |

Les formulaires restreignent aussi les choix : un enseignant ne peut créer une évaluation que sur ses cours
(le champ `cours` ne contient que ses cours ; une valeur forgée est rejetée).

## 5. Tests

`python manage.py test` exécute 53 tests (`*/tests.py`, jeu de données commun dans `comptes/tests_outils.py`).

| Scénario du sujet | Tests |
|---|---|
| 1. Étudiant : tableau de bord, seuls les cours de sa filière | `cours.tests` : `test_scenario_1_*` |
| 2. Cours d'une autre filière par l'URL → refusé | `test_scenario_2_cours_dune_autre_filiere_par_url` |
| 3. Enseignant : seulement ses cours | `test_scenario_3_enseignant_ne_voit_que_ses_cours` |
| 4. Cours d'un autre enseignant → refusé | `test_scenario_4_cours_dun_autre_enseignant_refuse` |
| 5. Étudiant : seulement ses notes | `evaluations.tests` : `test_scenario_5_*` |
| 6. Enseignant : notes de ses cours uniquement | `test_scenario_6_*` (saisie, refus, création limitée) |
| 7. Fonctions réservées à l'administrateur | `comptes.tests` : `test_scenario_7_*` |
| 8. Page privée sans connexion → connexion | `test_scenario_8_page_privee_sans_connexion_redirige` (17 URL) |
| 9. Formulaires : obligatoires, invalides, doublons, confirmations | `test_scenario_9_*` dans `cours`, `filiere`, `etudiants`, `evaluations` ; doublons d'inscription et de note |

Autres vérifications : inscription hors filière et cours inactif refusés par le modèle, suppression protégée,
rattachement d'un compte existant, visibilité des annonces et des brouillons, déconnexion uniquement en POST.

Les captures du dossier `captures/` illustrent ces scénarios (fichiers `9x_scenario*`) et les écrans principaux
sur ordinateur, tablette et téléphone.
