"""
Modèles de données de l'application de gestion de stock.
On a défini trois entités principales : Categorie, Produit et
HistoriqueModification. La relation entre Produit et Categorie est
une clé étrangère classique (un produit appartient à une catégorie).
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator


class Categorie(models.Model):
    """
    Représente une catégorie de produits.
    Par exemple : Informatique, Mobilier, Fournitures de bureau, etc.
    """
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nom de la catégorie"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse('produit_list') + f'?categorie={self.pk}'

    @property
    def nombre_produits(self):
        """Retourne le nombre de produits rattachés à cette catégorie."""
        return self.produit_set.count()


class Produit(models.Model):
    """
    Modèle central de l'application.
    Chaque produit possède une référence unique, un nom, une catégorie,
    une quantité en stock et un prix unitaire. Le seuil d'alerte permet
    de détecter automatiquement les ruptures de stock imminentes.
    """
    reference = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Référence"
    )
    nom = models.CharField(
        max_length=200,
        verbose_name="Nom du produit"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Catégorie"
    )
    quantite = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Quantité en stock"
    )
    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix unitaire (FCFA)"
    )
    seuil_alerte = models.PositiveIntegerField(
        default=5,
        verbose_name="Seuil d'alerte (stock minimum)"
    )
    date_ajout = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'ajout"
    )
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )
    ajoute_par = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produits_ajoutes',
        verbose_name="Ajouté par"
    )

    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']),
            models.Index(fields=['reference']),
            models.Index(fields=['quantite']),
        ]

    def __str__(self):
        return f"{self.reference} — {self.nom}"

    def get_absolute_url(self):
        return reverse('produit_detail', kwargs={'pk': self.pk})

    @property
    def en_alerte(self):
        """Retourne True si la quantité est inférieure ou égale au seuil d'alerte."""
        return self.quantite <= self.seuil_alerte

    @property
    def valeur_stock(self):
        """Calcule la valeur totale du stock pour ce produit (quantite * prix)."""
        return self.quantite * self.prix_unitaire

    def to_dict(self):
        """Retourne un dictionnaire représentant l'état du produit — utile pour les snapshots d'historique."""
        return {
            'reference': self.reference,
            'nom': self.nom,
            'categorie': self.categorie.nom if self.categorie else None,
            'quantite': self.quantite,
            'prix_unitaire': str(self.prix_unitaire),
            'seuil_alerte': self.seuil_alerte,
        }


class HistoriqueModification(models.Model):
    """
    Journal de toutes les modifications effectuées sur les produits.
    Chaque entrée enregistre qui a fait quoi, quand, et quelle était
    la valeur du produit avant et après la modification.
    """
    ACTION_CHOICES = [
        ('CREATION', 'Création'),
        ('MODIFICATION', 'Modification'),
        ('SUPPRESSION', 'Suppression'),
    ]

    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name='historique',
        verbose_name="Produit"
    )
    utilisateur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Utilisateur"
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name="Action"
    )
    detail = models.TextField(
        blank=True,
        verbose_name="Détail de la modification"
    )
    ancienne_valeur = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Valeur avant modification"
    )
    nouvelle_valeur = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Valeur après modification"
    )
    date_action = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date et heure"
    )

    class Meta:
        verbose_name = "Historique de modification"
        verbose_name_plural = "Historique des modifications"
        ordering = ['-date_action']

    def __str__(self):
        user_str = self.utilisateur.username if self.utilisateur else "Système"
        return f"{self.get_action_display()} — {self.produit.nom} par {user_str}"

    def get_action_badge_class(self):
        """Retourne la classe Bootstrap correspondant au type d'action."""
        classes = {
            'CREATION': 'success',
            'MODIFICATION': 'warning',
            'SUPPRESSION': 'danger',
        }
        return classes.get(self.action, 'secondary')

    @property
    def utilisateur_display(self):
        """
        Retourne le nom d'utilisateur ou 'Système' si l'utilisateur est null.
        Evite les erreurs de template quand la FK utilisateur est None.
        """
        return self.utilisateur.username if self.utilisateur else "Système"
