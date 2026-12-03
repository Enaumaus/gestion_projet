from django.contrib import admin

from .models import Inscription


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ('etudiant', 'cours', 'date_inscription')
    list_filter = ('cours__filiere', 'cours')
