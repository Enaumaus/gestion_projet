from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.shortcuts import redirect, render

from annonces.models import Annonce
from cours.models import Cours
from enseignants.models import Enseignant
from etudiants.models import Etudiant
from evaluations.models import Evaluation, Note
from filiere.models import Filiere
from inscriptions.models import Inscription

from .forms import InscriptionForm
from .roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role


def accueil(request):
    return render(request, 'comptes/accueil.html', {
        'chiffres': {
            'filieres': Filiere.objects.filter(statut=Filiere.Statut.ACTIVE).count(),
            'cours': Cours.objects.filter(statut=Cours.Statut.ACTIF).count(),
            'enseignants': Enseignant.objects.count(),
        },
    })


def inscription(request):
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            login(request, utilisateur)
            messages.success(request, 'Votre compte a été créé. Bienvenue !')
            return redirect('tableau_de_bord')
    else:
        form = InscriptionForm()
    return render(request, 'comptes/inscription.html', {'form': form})


class ConnexionView(LoginView):
    """Page de connexion unique pour tous les profils (guide IT211)."""

    template_name = 'comptes/connexion.html'
    redirect_authenticated_user = True


@login_required
def deconnexion(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Vous êtes déconnecté(e). À bientôt !')
        return redirect('accueil')
    return redirect('tableau_de_bord')


@login_required
def tableau_de_bord(request):
    """Un seul point d'entrée après connexion : le contenu dépend du profil."""
    user = request.user
    role = get_role(user)
    annonces = Annonce.objects.visibles_pour(user)[:3]

    if role == ADMIN:
        return _tableau_admin(request, annonces)
    if role == ENSEIGNANT:
        return _tableau_enseignant(request, user.profil_enseignant, annonces)
    if role == ETUDIANT:
        return _tableau_etudiant(request, user.profil_etudiant, annonces)
    return render(request, 'comptes/tableau_de_bord_attente.html', {'annonces': annonces})


def _tableau_admin(request, annonces):
    indicateurs = {
        'etudiants': Etudiant.objects.count(),
        'filieres': Filiere.objects.count(),
        'cours': Cours.objects.count(),
        'enseignants': Enseignant.objects.count(),
        'inscriptions': Inscription.objects.count(),
        'evaluations': Evaluation.objects.count(),
    }
    filieres = Filiere.objects.annotate(
        nb_cours=Count('cours', distinct=True), nb_etudiants=Count('etudiants', distinct=True)).order_by('code')
    return render(request, 'comptes/tableau_de_bord_admin.html', {
        'indicateurs': indicateurs,
        'filieres': filieres,
        'annonces': annonces,
        'comptes_en_attente': get_user_model().objects.filter(
            is_staff=False, profil_etudiant__isnull=True, profil_enseignant__isnull=True).count(),
        'cours_sans_inscrit': Cours.objects.filter(statut=Cours.Statut.ACTIF, inscriptions__isnull=True).count(),
    })


def _tableau_enseignant(request, enseignant, annonces):
    cours = (enseignant.cours.select_related('filiere')
             .annotate(nb_inscrits=Count('inscriptions', distinct=True),
                       nb_evaluations=Count('evaluations', distinct=True)).order_by('code'))
    evaluations = (Evaluation.objects.filter(cours__enseignant=enseignant).select_related('cours')
                   .annotate(nb_notes=Count('notes', distinct=True),
                             nb_inscrits=Count('cours__inscriptions', distinct=True))
                   .order_by('-date', '-pk')[:5])
    nb_etudiants = Etudiant.objects.filter(inscriptions__cours__enseignant=enseignant).distinct().count()
    a_completer = [e for e in evaluations if e.nb_notes < e.nb_inscrits]
    return render(request, 'comptes/tableau_de_bord_enseignant.html', {
        'enseignant': enseignant, 'cours': cours, 'evaluations': evaluations,
        'nb_etudiants': nb_etudiants, 'a_completer': a_completer, 'annonces': annonces,
    })


def _tableau_etudiant(request, etudiant, annonces):
    cours_filiere = Cours.objects.visibles_pour(request.user).select_related('enseignant__user')
    inscrit_ids = set(etudiant.inscriptions.values_list('cours_id', flat=True))
    mes_cours = [c for c in cours_filiere if c.pk in inscrit_ids]
    enseignants = {c.enseignant for c in mes_cours}
    notes = (Note.objects.filter(etudiant=etudiant)
             .select_related('evaluation__cours').order_by('-evaluation__date', '-pk')[:5])
    return render(request, 'comptes/tableau_de_bord_etudiant.html', {
        'etudiant': etudiant,
        'cours_filiere': cours_filiere,
        'inscrit_ids': inscrit_ids,
        'mes_cours': mes_cours,
        'enseignants': sorted(enseignants, key=lambda e: e.nom_complet),
        'notes': notes,
        'moyenne': etudiant.moyenne_generale(),
        'annonces': annonces,
    })


@login_required
def profil(request):
    return render(request, 'comptes/profil.html')
