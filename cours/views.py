from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comptes.acces import (AdminRequisMixin, PageMixin, PerimetreMixin, RoleRequisMixin,
                           SuppressionMixin, objet_dans_perimetre, role_requis)
from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role
from enseignants.models import Enseignant
from evaluations.models import Note
from filiere.models import Filiere
from inscriptions.models import Inscription

from .forms import CoursForm
from .models import Cours


class CoursListView(RoleRequisMixin, ListView):
    """Un seul écran, un périmètre par profil :
    administrateur -> tous les cours ; enseignant -> ses cours ;
    étudiant -> les cours actifs de sa filière."""

    roles = (ADMIN, ENSEIGNANT, ETUDIANT)
    model = Cours
    template_name = 'cours/liste.html'
    context_object_name = 'cours_list'
    paginate_by = 12

    def get_queryset(self):
        qs = (Cours.objects.visibles_pour(self.request.user)
              .select_related('filiere', 'enseignant__user')
              .annotate(nb_inscrits=Count('inscriptions', distinct=True),
                        nb_evaluations=Count('evaluations', distinct=True))
              .order_by('code'))
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(code__icontains=q) | Q(intitule__icontains=q))
        if get_role(self.request.user) == ADMIN:
            for param, champ in (('filiere', 'filiere_id'), ('enseignant', 'enseignant_id')):
                valeur = self.request.GET.get(param)
                if valeur and valeur.isdigit():
                    qs = qs.filter(**{champ: valeur})
            statut = self.request.GET.get('statut')
            if statut in Cours.Statut.values:
                qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        role = get_role(user)
        if role == ADMIN:
            ctx.update(filieres=Filiere.objects.all(), enseignants=Enseignant.objects.select_related('user'),
                       statuts=Cours.Statut.choices)
        elif role == ETUDIANT:
            ctx['inscrit_ids'] = set(user.profil_etudiant.inscriptions.values_list('cours_id', flat=True))
            ctx['filiere'] = user.profil_etudiant.filiere
        return ctx


class CoursDetailView(RoleRequisMixin, PerimetreMixin, DetailView):
    roles = (ADMIN, ENSEIGNANT, ETUDIANT)
    model = Cours
    template_name = 'cours/detail.html'
    context_object_name = 'cours'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user, cours = self.request.user, self.object
        if get_role(user) == ETUDIANT:
            etudiant = user.profil_etudiant
            ctx['inscription'] = cours.inscriptions.filter(etudiant=etudiant).first()
            ctx['mes_notes'] = (Note.objects.filter(etudiant=etudiant, evaluation__cours=cours)
                                .select_related('evaluation'))
        else:
            ctx['inscriptions'] = cours.inscriptions.select_related('etudiant__user')
            ctx['evaluations'] = cours.evaluations.annotate(nb_notes=Count('notes'))
            ctx['peut_gerer_notes'] = get_role(user) == ADMIN or cours.enseignant.user_id == user.pk
        return ctx


@require_POST
@role_requis(ETUDIANT)
def s_inscrire(request, pk):
    """Inscription de l'étudiant connecté à un cours de sa filière."""
    cours = objet_dans_perimetre(request.user, Cours, pk)
    inscription = Inscription(etudiant=request.user.profil_etudiant, cours=cours)
    try:
        inscription.full_clean()
    except ValidationError as erreur:
        messages.error(request, ' '.join(erreur.messages))
    else:
        inscription.save()
        messages.success(request, f'Vous êtes inscrit(e) au cours {cours.code}.')
    return redirect(cours.get_absolute_url())


class CoursCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Cours
    form_class = CoursForm
    template_name = 'partials/form_page.html'
    titre = 'Nouveau cours'
    sous_titre = 'Chaque cours appartient à une filière et a un enseignant responsable.'
    retour_url = reverse_lazy('cours:liste')
    success_message = 'Le cours « %(intitule)s » a été créé.'

    def get_initial(self):
        initial = super().get_initial()
        for champ in ('filiere', 'enseignant'):
            if self.request.GET.get(champ, '').isdigit():
                initial[champ] = self.request.GET[champ]
        return initial


class CoursUpdateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, UpdateView):
    model = Cours
    form_class = CoursForm
    template_name = 'partials/form_page.html'
    titre = 'Modifier le cours'
    success_message = 'Le cours « %(intitule)s » a été mis à jour.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


class CoursDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Cours
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('cours:liste')
    titre = 'Supprimer le cours'
    avertissement = 'Les inscriptions, évaluations et notes de ce cours seront également supprimées.'
    message_succes = 'Cours supprimé.'

    def get_retour_url(self):
        return self.object.get_absolute_url()
