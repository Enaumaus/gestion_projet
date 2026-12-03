from django.conf import settings

from .roles import ADMIN, ENSEIGNANT, ETUDIANT, LIBELLES, get_role


def plateforme(request):
    role = get_role(getattr(request, 'user', None))
    return {
        'PLATEFORME_NOM': getattr(settings, 'PLATEFORME_NOM', 'Plateforme pédagogique'),
        'role': role,
        'role_libelle': LIBELLES.get(role, ''),
        'est_admin': role == ADMIN,
        'est_enseignant': role == ENSEIGNANT,
        'est_etudiant': role == ETUDIANT,
        'AFFICHER_COMPTES_DEMO': getattr(settings, 'AFFICHER_COMPTES_DEMO', False),
    }
