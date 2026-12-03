from django.contrib import admin

from .models import Cours


@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ('code', 'intitule', 'filiere', 'enseignant', 'volume_horaire', 'statut')
    list_filter = ('filiere', 'statut')
    search_fields = ('code', 'intitule')
