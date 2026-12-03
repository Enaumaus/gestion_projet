from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comptes.acces import AdminRequisMixin, PageMixin, SuppressionMixin

from .forms import EnseignantForm
from .models import Enseignant


class EnseignantListView(AdminRequisMixin, ListView):
    model = Enseignant
    template_name = 'enseignants/liste.html'
    context_object_name = 'enseignants'
    paginate_by = 10

    def get_queryset(self):
        qs = Enseignant.objects.select_related('user').annotate(nb_cours=Count('cours')).order_by('user__last_name', 'user__first_name')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(matricule__icontains=q) | Q(user__first_name__icontains=q)
                           | Q(user__last_name__icontains=q) | Q(specialite__icontains=q))
        return qs


class EnseignantDetailView(AdminRequisMixin, DetailView):
    model = Enseignant
    template_name = 'enseignants/detail.html'
    context_object_name = 'enseignant'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cours'] = self.object.cours.select_related('filiere').annotate(nb_inscrits=Count('inscriptions'))
        return ctx


class EnseignantCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Enseignant
    form_class = EnseignantForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvel enseignant'
    sous_titre = 'Associez le profil à un compte existant ou créez son compte de connexion.'
    retour_url = reverse_lazy('enseignants:liste')

    def get_success_message(self, cleaned_data):
        return f"Le profil enseignant de {self.object.nom_complet} a été créé."


class EnseignantUpdateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, UpdateView):
    model = Enseignant
    form_class = EnseignantForm
    template_name = 'partials/form_page.html'
    titre = "Modifier l'enseignant"
    success_message = 'Profil enseignant mis à jour.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


class EnseignantDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Enseignant
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('enseignants:liste')
    titre = "Supprimer l'enseignant"
    avertissement = 'Le profil enseignant sera supprimé. Le compte de connexion est conservé, sans profil.'
    message_succes = 'Profil enseignant supprimé.'
    message_protege = ('Cet enseignant est responsable de cours. '
                       'Affectez ces cours à un autre enseignant avant de supprimer son profil.')

    def get_retour_url(self):
        return self.object.get_absolute_url()
