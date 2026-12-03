from django.urls import path

from . import views

app_name = 'inscriptions'

urlpatterns = [
    path('', views.InscriptionListView.as_view(), name='liste'),
    path('nouvelle/', views.InscriptionCreateView.as_view(), name='ajouter'),
    path('<int:pk>/supprimer/', views.InscriptionDeleteView.as_view(), name='supprimer'),
]
