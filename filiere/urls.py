from django.urls import path

from . import views

app_name = 'filiere'

urlpatterns = [
    path('', views.FiliereListView.as_view(), name='liste'),
    path('nouvelle/', views.FiliereCreateView.as_view(), name='ajouter'),
    path('<int:pk>/', views.FiliereDetailView.as_view(), name='detail'),
    path('<int:pk>/modifier/', views.FiliereUpdateView.as_view(), name='modifier'),
    path('<int:pk>/supprimer/', views.FiliereDeleteView.as_view(), name='supprimer'),
]
