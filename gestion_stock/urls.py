"""
Fichier de routage principal du projet.
On inclut ici les URLs de nos deux applications (stock et accounts)
ainsi que celles de l'administration Django.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('stock.urls')),
    path('accounts/', include('accounts.urls')),
]
