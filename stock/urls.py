"""
Routage des URLs de l'application stock.
Chaque URL est nommée pour faciliter les reverse() dans les templates et les vues.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Tableau de bord (page d'accueil de l'application)
    path('', views.DashboardView.as_view(), name='dashboard'),

    # CRUD Produits
    path('produits/', views.ProduitListView.as_view(), name='produit_list'),
    path('produits/ajouter/', views.ProduitCreateView.as_view(), name='produit_create'),
    path('produits/<int:pk>/', views.ProduitDetailView.as_view(), name='produit_detail'),
    path('produits/<int:pk>/modifier/', views.ProduitUpdateView.as_view(), name='produit_update'),
    path('produits/<int:pk>/supprimer/', views.ProduitDeleteView.as_view(), name='produit_delete'),

    # Fonctionnalités bonus
    path('export/csv/', views.export_csv, name='export_csv'),
    path('historique/', views.HistoriqueListView.as_view(), name='historique_list'),
    path('alertes/', views.AlertesView.as_view(), name='alertes'),
    path('categories/', views.CategorieListView.as_view(), name='categorie_list'),

    # Endpoint API pour Chart.js
    path('api/stock-data/', views.stock_data_api, name='stock_data_api'),
]
