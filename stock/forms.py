"""
Formulaires de l'application stock.
On utilise des ModelForm pour les entités principales, avec des widgets
Bootstrap personnalisés pour une meilleure intégration visuelle.
"""

from django import forms
from .models import Produit, Categorie
from .utils import generer_reference_produit


class ProduitForm(forms.ModelForm):
    """
    Formulaire d'ajout et de modification d'un produit.
    Les champs sont enrichis avec des placeholders et des classes Bootstrap.
    La validation vérifie notamment l'unicité de la référence.
    """

    class Meta:
        model = Produit
        fields = [
            'reference', 'nom', 'description', 'categorie',
            'quantite', 'prix_unitaire', 'seuil_alerte'
        ]
        widgets = {
            'reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex : PROD-0001',
            }),
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du produit',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description optionnelle du produit',
            }),
            'categorie': forms.Select(attrs={
                'class': 'form-select',
            }),
            'quantite': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0',
            }),
            'prix_unitaire': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'placeholder': '0.00',
            }),
            'seuil_alerte': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '5',
            }),
        }
        labels = {
            'reference': 'Référence produit',
            'nom': 'Nom du produit',
            'description': 'Description',
            'categorie': 'Catégorie',
            'quantite': 'Quantité en stock',
            'prix_unitaire': 'Prix unitaire (FCFA)',
            'seuil_alerte': "Seuil d'alerte",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Si c'est un nouveau produit, on pré-remplit la référence
        if not self.instance.pk:
            self.fields['reference'].initial = generer_reference_produit()

    def clean_quantite(self):
        quantite = self.cleaned_data.get('quantite')
        if quantite is not None and quantite < 0:
            raise forms.ValidationError("La quantité ne peut pas être négative.")
        return quantite

    def clean_prix_unitaire(self):
        prix = self.cleaned_data.get('prix_unitaire')
        if prix is not None and prix < 0:
            raise forms.ValidationError("Le prix ne peut pas être négatif.")
        return prix

    def clean_reference(self):
        reference = self.cleaned_data.get('reference')
        # On vérifie que la référence n'est pas déjà utilisée par un autre produit
        qs = Produit.objects.filter(reference=reference)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Cette référence est déjà utilisée par un autre produit.")
        return reference


class CategorieForm(forms.ModelForm):
    """Formulaire simple pour créer ou modifier une catégorie."""

    class Meta:
        model = Categorie
        fields = ['nom', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la catégorie',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Description (optionnelle)',
            }),
        }


class SearchForm(forms.Form):
    """
    Formulaire de recherche et de filtrage de la liste des produits.
    Permet de filtrer par nom/description, par catégorie et par statut d'alerte.
    """
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Rechercher un produit...',
            'autocomplete': 'off',
        }),
        label='Recherche'
    )
    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all(),
        required=False,
        empty_label='Toutes les catégories',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Catégorie'
    )
    en_alerte = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Stock faible uniquement'
    )
