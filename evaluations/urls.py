from django.urls import path

from . import views

app_name = 'evaluations'

urlpatterns = [
    path('', views.EvaluationListView.as_view(), name='liste'),
    path('nouvelle/', views.EvaluationCreateView.as_view(), name='ajouter'),
    path('mes-notes/', views.mes_notes, name='mes_notes'),
    path('<int:pk>/', views.EvaluationDetailView.as_view(), name='detail'),
    path('<int:pk>/notes/', views.saisie_notes, name='saisie_notes'),
    path('<int:pk>/modifier/', views.EvaluationUpdateView.as_view(), name='modifier'),
    path('<int:pk>/supprimer/', views.EvaluationDeleteView.as_view(), name='supprimer'),
]
