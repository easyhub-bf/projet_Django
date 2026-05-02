"""
Vues de l'application stock.
On utilise principalement des Class-Based Views (CBV) Django pour profiter
des fonctionnalités intégrées (pagination, gestion des formulaires, etc.).
Les vues sensibles sont protégées par LoginRequiredMixin.
"""

import json
from django.shortcuts import redirect
from django.views.generic import (
    TemplateView, ListView, DetailView,
    CreateView, UpdateView, DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q, F, Count
from django.http import JsonResponse
from accounts.mixins import GestionnaireRequiredMixin

from .models import Produit, Categorie, HistoriqueModification
from .forms import ProduitForm, SearchForm
from .utils import export_produits_csv, get_stats_dashboard


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Vue principale du tableau de bord.
    On y affiche les statistiques globales du stock et les graphiques Chart.js.
    """
    template_name = 'stock/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        stats = get_stats_dashboard()

        # Données pour le graphique en barres (quantité par catégorie)
        labels_categories = [
            d['categorie__nom'] or 'Non catégorisé'
            for d in stats['data_categories']
        ]
        quantites_categories = [
            d['total_quantite'] or 0
            for d in stats['data_categories']
        ]
        valeurs_categories = [
            float(d['total_valeur'] or 0)
            for d in stats['data_categories']
        ]

        # 5 produits les plus critiques (stock le plus faible)
        produits_critiques = Produit.objects.filter(
            quantite__lte=F('seuil_alerte')
        ).order_by('quantite').select_related('categorie')[:5]

        # 5 dernières modifications pour le tableau d'activité récente
        historique_recent = HistoriqueModification.objects.select_related(
            'produit', 'utilisateur'
        ).order_by('-date_action')[:5]

        context.update({
            'total_produits': stats['total_produits'],
            'valeur_totale': stats['valeur_totale'],
            'nb_alertes': stats['nb_alertes'],
            'nb_categories': stats['nb_categories'],
            'produits_rupture': stats['produits_rupture'],
            'produits_critiques': produits_critiques,
            'historique_recent': historique_recent,
            # Données JSON pour Chart.js
            'labels_categories_json': json.dumps(labels_categories),
            'quantites_categories_json': json.dumps(quantites_categories),
            'valeurs_categories_json': json.dumps(valeurs_categories),
        })
        return context


class ProduitListView(LoginRequiredMixin, ListView):
    """
    Liste paginée des produits avec recherche et filtres dynamiques.
    On supporte le tri par plusieurs colonnes via le paramètre GET 'sort'.
    """
    model = Produit
    template_name = 'stock/product_list.html'
    context_object_name = 'produits'
    paginate_by = 10

    def get_queryset(self):
        queryset = Produit.objects.select_related('categorie', 'ajoute_par')

        # Récupération des paramètres de filtrage depuis l'URL
        q = self.request.GET.get('q', '').strip()
        categorie_id = self.request.GET.get('categorie', '')
        en_alerte = self.request.GET.get('en_alerte', '')
        sort = self.request.GET.get('sort', 'nom')

        # Filtre par recherche textuelle (nom, description, référence)
        if q:
            queryset = queryset.filter(
                Q(nom__icontains=q) |
                Q(description__icontains=q) |
                Q(reference__icontains=q) |
                Q(categorie__nom__icontains=q)
            )

        # Filtre par catégorie
        if categorie_id:
            queryset = queryset.filter(categorie_id=categorie_id)

        # Filtre stock faible uniquement
        if en_alerte:
            queryset = queryset.filter(quantite__lte=F('seuil_alerte'))

        # Tri dynamique — on accepte uniquement les colonnes connues
        colonnes_autorisees = {
            'nom': 'nom',
            '-nom': '-nom',
            'quantite': 'quantite',
            '-quantite': '-quantite',
            'prix_unitaire': 'prix_unitaire',
            '-prix_unitaire': '-prix_unitaire',
            'date_ajout': 'date_ajout',
            '-date_ajout': '-date_ajout',
            'reference': 'reference',
        }
        champ_tri = colonnes_autorisees.get(sort, 'nom')
        queryset = queryset.order_by(champ_tri)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = SearchForm(self.request.GET)
        context['categories'] = Categorie.objects.all()
        context['sort_actuel'] = self.request.GET.get('sort', 'nom')
        context['q'] = self.request.GET.get('q', '')
        context['categorie_selectionnee'] = self.request.GET.get('categorie', '')
        context['en_alerte_filtre'] = self.request.GET.get('en_alerte', '')
        return context


class ProduitDetailView(LoginRequiredMixin, DetailView):
    """Vue de détail d'un produit avec son historique de modifications."""
    model = Produit
    template_name = 'stock/product_detail.html'
    context_object_name = 'produit'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['historique'] = self.object.historique.select_related(
            'utilisateur'
        ).order_by('-date_action')[:10]
        return context


class ProduitCreateView(GestionnaireRequiredMixin, CreateView):
    """
    Vue de création d'un nouveau produit.
    On attribue automatiquement l'utilisateur connecté comme auteur.
    """
    model = Produit
    form_class = ProduitForm
    template_name = 'stock/product_form.html'
    success_url = reverse_lazy('produit_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titre_page'] = 'Ajouter un produit'
        context['bouton_submit'] = 'Enregistrer le produit'
        return context

    def form_valid(self, form):
        # On associe l'utilisateur connecté avant la sauvegarde
        form.instance.ajoute_par = self.request.user
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Le produit "{self.object.nom}" a bien été ajouté au stock.'
        )
        return response

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Des erreurs ont été détectées dans le formulaire. Veuillez les corriger.'
        )
        return super().form_invalid(form)


class ProduitUpdateView(GestionnaireRequiredMixin, UpdateView):
    """
    Vue de modification d'un produit existant.
    On capture l'état avant modification via le signal pre_save.
    """
    model = Produit
    form_class = ProduitForm
    template_name = 'stock/product_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titre_page'] = f'Modifier : {self.object.nom}'
        context['bouton_submit'] = 'Enregistrer les modifications'
        context['est_modification'] = True
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        produit = self.object

        # Alerte si le stock vient de passer en dessous du seuil
        if produit.en_alerte:
            messages.warning(
                self.request,
                f'Attention : le stock du produit "{produit.nom}" est en dessous '
                f'du seuil d\'alerte ({produit.quantite}/{produit.seuil_alerte} unités).'
            )
        else:
            messages.success(
                self.request,
                f'Le produit "{produit.nom}" a bien été mis à jour.'
            )
        return response

    def get_success_url(self):
        return reverse_lazy('produit_detail', kwargs={'pk': self.object.pk})


class ProduitDeleteView(GestionnaireRequiredMixin, DeleteView):
    """
    Vue de suppression d'un produit avec page de confirmation.
    Le signal pre_delete se chargera d'enregistrer la suppression dans l'historique.
    """
    model = Produit
    template_name = 'stock/product_confirm_delete.html'
    success_url = reverse_lazy('produit_list')
    context_object_name = 'produit'

    def form_valid(self, form):
        nom_produit = self.object.nom
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Le produit "{nom_produit}" a bien été supprimé du stock.'
        )
        return response


class HistoriqueListView(LoginRequiredMixin, ListView):
    """
    Journal de toutes les modifications effectuées sur les produits.
    On peut filtrer par type d'action et par utilisateur.
    """
    model = HistoriqueModification
    template_name = 'stock/historique_list.html'
    context_object_name = 'historique'
    paginate_by = 20

    def get_queryset(self):
        queryset = HistoriqueModification.objects.select_related(
            'produit', 'utilisateur'
        ).order_by('-date_action')

        action = self.request.GET.get('action', '')
        if action in ['CREATION', 'MODIFICATION', 'SUPPRESSION']:
            queryset = queryset.filter(action=action)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action_filtre'] = self.request.GET.get('action', '')
        return context


class AlertesView(LoginRequiredMixin, ListView):
    """Liste des produits dont le stock est en dessous du seuil d'alerte."""
    template_name = 'stock/alertes.html'
    context_object_name = 'produits_en_alerte'

    def get_queryset(self):
        return Produit.objects.filter(
            quantite__lte=F('seuil_alerte')
        ).select_related('categorie').order_by('quantite')


class CategorieListView(LoginRequiredMixin, ListView):
    """Liste des catégories avec le nombre de produits dans chacune."""
    model = Categorie
    template_name = 'stock/categorie_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Categorie.objects.annotate(
            nb_produits=Count('produit')
        ).order_by('nom')


def export_csv(request):
    """
    Vue FBV pour l'export du stock en fichier CSV.
    On applique les mêmes filtres que la liste si des paramètres sont présents.
    """
    if not request.user.is_authenticated:
        return redirect('login')

    queryset = Produit.objects.select_related('categorie').order_by('nom')

    # On peut filtrer l'export (même logique que la liste)
    q = request.GET.get('q', '').strip()
    categorie_id = request.GET.get('categorie', '')
    en_alerte = request.GET.get('en_alerte', '')

    if q:
        queryset = queryset.filter(
            Q(nom__icontains=q) | Q(reference__icontains=q)
        )
    if categorie_id:
        queryset = queryset.filter(categorie_id=categorie_id)
    if en_alerte:
        queryset = queryset.filter(quantite__lte=F('seuil_alerte'))

    return export_produits_csv(queryset)


def stock_data_api(request):
    """
    Endpoint JSON pour alimenter les graphiques Chart.js du dashboard.
    Retourne les données agrégées par catégorie et les produits en alerte.
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Non autorisé'}, status=401)

    stats = get_stats_dashboard()
    return JsonResponse({
        'labels': [d['categorie__nom'] or 'N/A' for d in stats['data_categories']],
        'quantites': [d['total_quantite'] or 0 for d in stats['data_categories']],
        'valeurs': [float(d['total_valeur'] or 0) for d in stats['data_categories']],
        'nb_alertes': stats['nb_alertes'],
        'total_produits': stats['total_produits'],
    })
