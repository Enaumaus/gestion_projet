from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView

from comptes.acces import AdminRequisMixin, PageMixin, RoleRequisMixin, SuppressionMixin
from comptes.roles import ADMIN, ENSEIGNANT, ETUDIANT, get_role
from cours.models import Cours
from filiere.models import Filiere

from .forms import InscriptionForm
from .models import Inscription


class InscriptionListView(RoleRequisMixin, ListView):
    roles = (ADMIN, ENSEIGNANT, ETUDIANT)
    model = Inscription
    template_name = 'inscriptions/liste.html'
    context_object_name = 'inscriptions'
    paginate_by = 15

    def get_queryset(self):
        qs = (Inscription.objects.visibles_pour(self.request.user)
              .select_related('etudiant__user', 'etudiant__filiere', 'cours__filiere', 'cours__enseignant__user'))
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(etudiant__matricule__icontains=q) | Q(etudiant__user__last_name__icontains=q)
                           | Q(etudiant__user__first_name__icontains=q) | Q(cours__code__icontains=q)
                           | Q(cours__intitule__icontains=q))
        cours = self.request.GET.get('cours')
        if cours and cours.isdigit():
            qs = qs.filter(cours_id=cours)
        filiere = self.request.GET.get('filiere')
        if filiere and filiere.isdigit() and get_role(self.request.user) == ADMIN:
            qs = qs.filter(cours__filiere_id=filiere)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cours_filtre'] = Cours.objects.visibles_pour(self.request.user)
        if get_role(self.request.user) == ADMIN:
            ctx['filieres'] = Filiere.objects.all()
        return ctx


class InscriptionCreateView(AdminRequisMixin, PageMixin, SuccessMessageMixin, CreateView):
    model = Inscription
    form_class = InscriptionForm
    template_name = 'partials/form_page.html'
    titre = 'Nouvelle inscription'
    sous_titre = "Inscrire un étudiant à un cours de sa filière."
    retour_url = reverse_lazy('inscriptions:liste')
    success_url = reverse_lazy('inscriptions:liste')
    bouton = 'Inscrire'

    def get_initial(self):
        initial = super().get_initial()
        for champ in ('etudiant', 'cours'):
            if self.request.GET.get(champ, '').isdigit():
                initial[champ] = self.request.GET[champ]
        return initial

    def get_success_message(self, cleaned_data):
        return f"{self.object.etudiant.nom_complet} est inscrit(e) au cours {self.object.cours.code}."


class InscriptionDeleteView(AdminRequisMixin, PageMixin, SuppressionMixin, DeleteView):
    model = Inscription
    template_name = 'partials/confirm_delete.html'
    success_url = reverse_lazy('inscriptions:liste')
    titre = "Annuler l'inscription"
    retour_url = reverse_lazy('inscriptions:liste')
    avertissement = "Les notes de l'étudiant dans ce cours restent enregistrées mais il n'apparaîtra plus parmi les inscrits."
    message_succes = 'Inscription annulée.'
