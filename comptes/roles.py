"""Détermination du profil d'un utilisateur connecté.

Un seul mécanisme de connexion (celui du guide IT211). Après authentification,
le profil est déduit du compte Django :

- administrateur : compte « personnel » (is_staff) ou superutilisateur ;
- enseignant     : compte lié à un profil Enseignant ;
- étudiant       : compte lié à un profil Etudiant ;
- sans profil    : compte créé via l'inscription publique, pas encore rattaché.

Ce module n'importe aucun modèle des autres applications, pour éviter les
imports circulaires : il s'appuie sur les relations inverses
(`user.profil_enseignant`, `user.profil_etudiant`).
"""

ADMIN = 'admin'
ENSEIGNANT = 'enseignant'
ETUDIANT = 'etudiant'
SANS_PROFIL = 'sans_profil'
VISITEUR = 'visiteur'

LIBELLES = {
    ADMIN: 'Administrateur',
    ENSEIGNANT: 'Enseignant',
    ETUDIANT: 'Étudiant',
    SANS_PROFIL: 'Compte en attente',
    VISITEUR: 'Visiteur',
}


def get_role(user):
    if user is None or not user.is_authenticated:
        return VISITEUR
    role = getattr(user, '_role_cache', None)
    if role:
        return role
    if user.is_staff or user.is_superuser:
        role = ADMIN
    elif hasattr(user, 'profil_enseignant'):
        role = ENSEIGNANT
    elif hasattr(user, 'profil_etudiant'):
        role = ETUDIANT
    else:
        role = SANS_PROFIL
    user._role_cache = role
    return role


def est_admin(user):
    return get_role(user) == ADMIN


def est_enseignant(user):
    return get_role(user) == ENSEIGNANT


def est_etudiant(user):
    return get_role(user) == ETUDIANT
