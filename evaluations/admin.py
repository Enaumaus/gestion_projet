from django.contrib import admin

from .models import Evaluation, Note


class NoteInline(admin.TabularInline):
    model = Note
    extra = 0


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('intitule', 'cours', 'type', 'date', 'bareme')
    list_filter = ('type', 'cours')
    inlines = [NoteInline]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('etudiant', 'evaluation', 'valeur')
    list_filter = ('evaluation__cours',)
