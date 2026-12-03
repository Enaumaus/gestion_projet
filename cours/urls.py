from django.urls import path

from . import views

app_name = 'cours'

urlpatterns = [
    path('', views.CoursListView.as_view(), name='liste'),
    path('nouveau/', views.CoursCreateView.as_view(), name='ajouter'),
    path('<int:pk>/', views.CoursDetailView.as_view(), name='detail'),
    path('<int:pk>/inscription/', views.s_inscrire, name='s_inscrire'),
    path('<int:pk>/modifier/', views.CoursUpdateView.as_view(), name='modifier'),
    path('<int:pk>/supprimer/', views.CoursDeleteView.as_view(), name='supprimer'),
]
