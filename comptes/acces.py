"""Outils de contrôle d'accès, appliqués côté serveur dans toutes les vues.

- `RoleRequisMixin` / `role_requis` : réservent une vue à certains profils.
  Visiteur anonyme -> redirection vers la connexion ; profil non autorisé -> 403.
- `PerimetreMixin` : pour les vues de détail/modification, l'objet doit appartenir
  au périmètre de l'utilisateur (`Model.objects.visibles_pour(user)`), sinon 403.
  Modifier l'identifiant dans l'URL ne permet donc pas de contourner les règles.
"""
from functools import wraps

from django.contrib import messages
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect

from .roles import ADMIN, get_role

MESSAGE_REFUS = "Vous n'avez pas les droits nécessaires pour accéder à cette page."


class RoleRequisMixin(AccessMixin):
    roles = ()  # vide = tout utilisateur connecté

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.roles and get_role(request.user) not in self.roles:
            raise PermissionDenied(MESSAGE_REFUS)
        return super().dispatch(request, *args, **kwargs)


class AdminRequisMixin(RoleRequisMixin):
    roles = (ADMIN,)


def role_requis(*roles):
    """Décorateur équivalent à RoleRequisMixin pour les vues fonctions."""
    def decorateur(vue):
        @wraps(vue)
        def enveloppe(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if roles and get_role(request.user) not in roles:
                raise PermissionDenied(MESSAGE_REFUS)
            return vue(request, *args, **kwargs)
        return enveloppe
    return decorateur


def objet_dans_perimetre(user, model, pk, queryset=None):
    """404 si l'objet n'existe pas, 403 s'il existe hors du périmètre de l'utilisateur."""
    obj = get_object_or_404(model, pk=pk)
    perimetre = queryset if queryset is not None else model.objects.visibles_pour(user)
    if not perimetre.filter(pk=obj.pk).exists():
        raise PermissionDenied("Cet élément ne fait pas partie de votre périmètre.")
    return obj


class PerimetreMixin:
    """À combiner avec DetailView / UpdateView / DeleteView."""

    def get_perimetre(self):
        return self.model.objects.visibles_pour(self.request.user)

    def get_object(self, queryset=None):
        return objet_dans_perimetre(
            self.request.user, self.model, self.kwargs['pk'], self.get_perimetre()
        )


class PageMixin:
    """Ajoute titre, sous-titre et lien de retour au contexte des pages génériques."""

    titre = ''
    sous_titre = ''
    retour_url = None
    bouton = 'Enregistrer'

    def get_titre(self):
        return self.titre

    def get_sous_titre(self):
        return self.sous_titre

    def get_retour_url(self):
        return self.retour_url

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            titre=self.get_titre(),
            sous_titre=self.get_sous_titre(),
            retour_url=self.get_retour_url(),
            bouton=self.bouton,
        )
        return ctx


class SuppressionMixin:
    """DeleteView : message de succès, et message clair si des données liées bloquent."""

    message_succes = "Suppression effectuée."
    message_protege = "Suppression impossible : des données y sont encore rattachées."
    avertissement = "Cette action est définitive."

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['avertissement'] = self.avertissement
        return ctx

    def form_valid(self, form):
        self.object = self.get_object()
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(self.request, self.message_protege)
            return redirect(self.request.path)
        messages.success(self.request, self.message_succes)
        return redirect(self.get_success_url())
