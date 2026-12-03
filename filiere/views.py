from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from django.contrib.messages.views import SuccessMessageMixin

from comptes.acces import AdminRequisMixin, PageMixin, SuppressionMixin

from .forms import FiliereForm
from .models import Filiere


class FiliereListView(AdminRequisMixin, ListView):
    model = Filiere
    template_name = 'filiere/liste.html'
    context_object_name = 'filieres'
    paginate_by = 10

    def get_queryset(self):
        qs = Filiere.objects.annotate(
            nb_cours=Count('cours', distinct=True),
            nb_etudiants=Count('etudiants', distinct=True),
        ).order_by('code')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(code__icontains=q) | Q(intitule__icontains=q))
        statut = self.request.GET.get('statut')
        if statut in Filiere.Statut.values:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuts'] = Filiere.Statut.choices
        return ctx


class FiliereDetailView(AdminRequisMixin, DetailView):
    model = Filiere
    template_name = 'filiere/detail.html'
    context_object_name = 'filiere'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cours'] = self.object.cours.select_related('enseignant__user').annotate(nb_inscrits=Count('inscriptions'))
        ctx['etudiants'] = self.object.etudiants.select_related('user')
        return ctx


class FiliereCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Filiere
    form_class = FiliereForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvelle filière'
    sous_titre = 'Renseignez les informations de la filière.'
    retour_url = reverse_lazy('filiere:liste')
    success_message = 'La filière « %(intitule)s » a été créée.'


class FiliereUpdateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, UpdateView):
    model = Filiere
    form_class = FiliereForm
    template_name = 'partials/form_page.html'
    titre = 'Modifier la filière'
    success_message = 'La filière « %(intitule)s » a été mise à jour.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


class FiliereDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Filiere
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('filiere:liste')
    titre = 'Supprimer la filière'
    message_succes = 'Filière supprimée.'
    message_protege = ('Cette filière contient encore des cours ou des étudiants. '
                       'Réaffectez-les ou supprimez-les avant de supprimer la filière.')

    def get_retour_url(self):
        return self.object.get_absolute_url()
