from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Avg, Count, Max, Min, Q
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comptes.acces import (PageMixin, PerimetreMixin, RoleRequisMixin, SuppressionMixin,
                           objet_dans_perimetre, role_requis)
from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT
from cours.models import Cours
from etudiants.models import Etudiant

from .forms import EvaluationForm, SaisieNotesForm
from .models import Evaluation, Note

GESTIONNAIRES = (ADMIN, ENSEIGNANT)


class GestionEvaluationMixin(RoleRequisMixin, PerimetreMixin):
    """Évaluations modifiables uniquement par l'admin ou l'enseignant du cours."""

    roles = GESTIONNAIRES
    model = Evaluation

    def get_perimetre(self):
        return Evaluation.objects.gerables_par(self.request.user)


class EvaluationListView(RoleRequisMixin, ListView):
    roles = GESTIONNAIRES
    model = Evaluation
    template_name = 'evaluations/liste.html'
    context_object_name = 'evaluations'
    paginate_by = 12

    def get_queryset(self):
        qs = (Evaluation.objects.gerables_par(self.request.user)
              .select_related('cours__filiere')
              .annotate(nb_notes=Count('notes', distinct=True),
                        nb_inscrits=Count('cours__inscriptions', distinct=True),
                        moyenne=Avg('notes__valeur'))
              .order_by('-date', '-pk'))
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(intitule__icontains=q) | Q(cours__code__icontains=q) | Q(cours__intitule__icontains=q))
        cours = self.request.GET.get('cours')
        if cours and cours.isdigit():
            qs = qs.filter(cours_id=cours)
        type_ = self.request.GET.get('type')
        if type_ in Evaluation.Type.values:
            qs = qs.filter(type=type_)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cours_filtre'] = Cours.objects.visibles_pour(self.request.user)
        ctx['types'] = Evaluation.Type.choices
        return ctx


class EvaluationDetailView(GestionEvaluationMixin, DetailView):
    template_name = 'evaluations/detail.html'
    context_object_name = 'evaluation'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ev = self.object
        notes = {n.etudiant_id: n for n in ev.notes.all()}
        inscrits = Etudiant.objects.filter(inscriptions__cours=ev.cours).select_related('user')
        ctx['lignes'] = [{'etudiant': e, 'note': notes.get(e.pk)} for e in inscrits]
        ctx['stats'] = ev.notes.aggregate(moyenne=Avg('valeur'), mini=Min('valeur'), maxi=Max('valeur'),
                                          nb=Count('pk'))
        ctx['nb_inscrits'] = len(ctx['lignes'])
        ctx['nb_reussite'] = ev.notes.filter(valeur__gte=ev.bareme / 2).count()
        return ctx


class EvaluationCreateView(RoleRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    roles = GESTIONNAIRES
    model = Evaluation
    form_class = EvaluationForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvelle évaluation'
    sous_titre = 'Devoir, examen ou projet : les notes se saisissent ensuite.'
    retour_url = reverse_lazy('evaluations:liste')
    success_message = 'Évaluation « %(intitule)s » créée. Vous pouvez maintenant saisir les notes.'

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), 'user': self.request.user}

    def get_initial(self):
        initial = super().get_initial()
        if self.request.GET.get('cours', '').isdigit():
            initial['cours'] = self.request.GET['cours']
        return initial

    def get_success_url(self):
        return reverse_lazy('evaluations:saisie_notes', args=[self.object.pk])


class EvaluationUpdateView(GestionEvaluationMixin, PageMixin, SuccessMessageMixin, UpdateView):
    form_class = EvaluationForm
    template_name = 'partials/form_page.html'
    titre = "Modifier l'évaluation"
    success_message = 'Évaluation mise à jour.'

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), 'user': self.request.user}

    def get_retour_url(self):
        return self.object.get_absolute_url()


class EvaluationDeleteView(GestionEvaluationMixin, PageMixin, SuppressionMixin, DeleteView):
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('evaluations:liste')
    titre = "Supprimer l'évaluation"
    avertissement = 'Toutes les notes saisies pour cette évaluation seront supprimées.'
    message_succes = 'Évaluation supprimée.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


@role_requis(*GESTIONNAIRES)
def saisie_notes(request, pk):
    evaluation = objet_dans_perimetre(request.user, Evaluation, pk,
                                      Evaluation.objects.gerables_par(request.user))
    inscrits = (Etudiant.objects.filter(inscriptions__cours=evaluation.cours)
                .select_related('user').order_by('user__last_name', 'user__first_name'))
    notes = {n.etudiant_id: n for n in evaluation.notes.all()}
    form = SaisieNotesForm(request.POST or None, evaluation=evaluation, inscrits=inscrits, notes=notes)

    if request.method == 'POST':
        if form.is_valid():
            enregistrees = supprimees = 0
            with transaction.atomic():
                for etudiant in form.inscrits:
                    valeur = form.cleaned_data[f'note_{etudiant.pk}']
                    commentaire = form.cleaned_data[f'commentaire_{etudiant.pk}']
                    existante = notes.get(etudiant.pk)
                    if valeur is None:
                        if existante:
                            existante.delete()
                            supprimees += 1
                        continue
                    note = existante or Note(evaluation=evaluation, etudiant=etudiant)
                    note.valeur, note.commentaire = valeur, commentaire
                    note.full_clean()
                    note.save()
                    enregistrees += 1
            texte = f'{enregistrees} note(s) enregistrée(s).'
            if supprimees:
                texte += f' {supprimees} note(s) effacée(s).'
            messages.success(request, texte)
            return redirect(evaluation.get_absolute_url())
        messages.error(request, 'Certaines notes sont invalides : corrigez les champs signalés en rouge.')

    return render(request, 'evaluations/saisie_notes.html', {'evaluation': evaluation, 'form': form})


@role_requis(ETUDIANT)
def mes_notes(request):
    """L'étudiant ne voit que ses propres notes : le filtre est fait sur son profil."""
    etudiant = request.user.profil_etudiant
    notes = (Note.objects.filter(etudiant=etudiant)
             .select_related('evaluation__cours__enseignant__user')
             .order_by('evaluation__cours__code', '-evaluation__date'))
    par_cours = {}
    for note in notes:
        bloc = par_cours.setdefault(note.evaluation.cours, [])
        bloc.append(note)
    synthese = [{'cours': c, 'notes': ns, 'moyenne': sum(n.sur_20 for n in ns) / len(ns)}
                for c, ns in par_cours.items()]
    return render(request, 'evaluations/mes_notes.html', {
        'synthese': synthese,
        'moyenne_generale': etudiant.moyenne_generale(),
        'nb_notes': len(notes),
    })
