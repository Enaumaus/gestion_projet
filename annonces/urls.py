from django.urls import path

from . import views

app_name = 'annonces'

urlpatterns = [
    path('', views.AnnonceListView.as_view(), name='liste'),
    path('nouvelle/', views.AnnonceCreateView.as_view(), name='ajouter'),
    path('<int:pk>/', views.AnnonceDetailView.as_view(), name='detail'),
    path('<int:pk>/modifier/', views.AnnonceUpdateView.as_view(), name='modifier'),
    path('<int:pk>/supprimer/', views.AnnonceDeleteView.as_view(), name='supprimer'),
]
