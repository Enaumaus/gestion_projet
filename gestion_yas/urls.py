from django.contrib import admin
from django.urls import include, path

from comptes import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.accueil, name='accueil'),
    path('comptes/', include('comptes.urls')),
    path('filieres/', include('filiere.urls')),
    path('cours/', include('cours.urls')),
    path('enseignants/', include('enseignants.urls')),
    path('etudiants/', include('etudiants.urls')),
    path('inscriptions/', include('inscriptions.urls')),
    path('evaluations/', include('evaluations.urls')),
    path('annonces/', include('annonces.urls')),
]
