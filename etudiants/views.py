from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comptes.acces import AdminRequisMixin, PageMixin, PerimetreMixin, RoleRequisMixin, SuppressionMixin
from comptes.roles import ADMIN, ENSEIGNANT, get_role
from evaluations.models import Note
from filiere.models import Filiere
from inscriptions.models import Inscription

from .forms import EtudiantForm
from .models import Etudiant


class EtudiantListView(RoleRequisMixin, ListView):
    """Administrateur : tous les étudiants. Enseignant : les inscrits à ses cours."""

    roles = (ADMIN, ENSEIGNANT)
    model = Etudiant
    template_name = 'etudiants/liste.html'
    context_object_name = 'etudiants'
    paginate_by = 12

    def get_queryset(self):
        qs = Etudiant.objects.visibles_pour(self.request.user).select_related('user', 'filiere')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(matricule__icontains=q) | Q(user__first_name__icontains=q)
                           | Q(user__last_name__icontains=q) | Q(user__email__icontains=q))
        filiere = self.request.GET.get('filiere')
        if filiere and filiere.isdigit():
            qs = qs.filter(filiere_id=filiere)
        cours = self.request.GET.get('cours')
        if cours and cours.isdigit():
            qs = qs.filter(inscriptions__cours_id=cours)
        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        if get_role(user) == ADMIN:
            ctx['filieres'] = Filiere.objects.all()
        else:
            ctx['mes_cours'] = user.profil_enseignant.cours.all()
        return ctx


class EtudiantDetailView(RoleRequisMixin, PerimetreMixin, DetailView):
    model = Etudiant
    template_name = 'etudiants/detail.html'
    context_object_name = 'etudiant'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        # l'enseignant ne voit que ce qui concerne ses propres cours
        ctx['inscriptions'] = (Inscription.objects.visibles_pour(user)
                               .filter(etudiant=self.object).select_related('cours__enseignant__user'))
        ctx['notes'] = (Note.objects.visibles_pour(user)
                        .filter(etudiant=self.object).select_related('evaluation__cours'))
        return ctx


class EtudiantCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Etudiant
    form_class = EtudiantForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvel étudiant'
    sous_titre = 'Associez le profil à un compte existant ou créez son compte de connexion.'
    retour_url = reverse_lazy('etudiants:liste')

    def get_success_message(self, cleaned_data):
        return f"Le profil étudiant de {self.object.nom_complet} a été créé."


class EtudiantUpdateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, UpdateView):
    model = Etudiant
    form_class = EtudiantForm
    template_name = 'partials/form_page.html'
    titre = "Modifier l'étudiant"
    success_message = 'Profil étudiant mis à jour.'

    def get_retour_url(self):
        return self.object.get_absolute_url()


class EtudiantDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Etudiant
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('etudiants:liste')
    titre = "Supprimer l'étudiant"
    avertissement = ('Le profil, ses inscriptions et ses notes seront supprimés. '
                     'Le compte de connexion est conservé, sans profil.')
    message_succes = 'Profil étudiant supprimé.'

    def get_retour_url(self):
        return self.object.get_absolute_url()
