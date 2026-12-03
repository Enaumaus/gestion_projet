from django.contrib import admin

from .models import Annonce


@admin.register(Annonce)
class AnnonceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'cible', 'publiee', 'epinglee', 'date_publication')
    list_filter = ('cible', 'publiee')
    search_fields = ('titre', 'contenu')
