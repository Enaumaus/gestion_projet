from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comptes.acces import AdminRequisMixin, PageMixin, PerimetreMixin, RoleRequisMixin, SuppressionMixin
from comptes.roles import ADMIN, get_role

from .forms import AnnonceForm
from .models import Annonce


class AnnonceListView(RoleRequisMixin, ListView):
    model = Annonce
    template_name = 'annonces/liste.html'
    context_object_name = 'annonces'
    paginate_by = 10

    def get_queryset(self):
        qs = Annonce.objects.visibles_pour(self.request.user).select_related('auteur')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(titre__icontains=q) | Q(contenu__icontains=q))
        if get_role(self.request.user) == ADMIN:
            cible = self.request.GET.get('cible')
            if cible in Annonce.Cible.values:
                qs = qs.filter(cible=cible)
            etat = self.request.GET.get('etat')
            if etat == 'publiee':
                qs = qs.publiees()
            elif etat == 'brouillon':
                qs = qs.filter(publiee=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cibles'] = Annonce.Cible.choices
        ctx['now'] = timezone.now()
        return ctx


class AnnonceDetailView(RoleRequisMixin, PerimetreMixin, DetailView):
    model = Annonce
    template_name = 'annonces/detail.html'
    context_object_name = 'annonce'


class AnnonceCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Annonce
    form_class = AnnonceForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvelle annonce'
    sous_titre = 'Informez les étudiants, les enseignants ou toute la communauté.'
    retour_url = reverse_lazy('annonces:liste')
    bouton = 'Publier'
    success_message = 'Annonce « %(titre)s » enregistrée.'

    def form_valid(self, form):
        form.instance.auteur = self.request.user
        return super().form_valid(form)


class AnnonceUpdateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, UpdateView):
    model = Annonce
    form_class = AnnonceForm
    template_name = 'partials/form_page.html'
    titre = "Modifier l'annonce"
    success_message = 'Annonce mise à jour.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


class AnnonceDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Annonce
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('annonces:liste')
    titre = "Supprimer l'annonce"
    message_succes = 'Annonce supprimée.'

    def get_retour_url(self):
        return self.object.get_absolute_url()
