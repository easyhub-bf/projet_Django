"""
Commande de gestion Django pour peupler la base de données avec des données de test.
Utilisation : python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db.models.signals import pre_save, post_save
from stock.models import Categorie, Produit, HistoriqueModification
from stock.signals import capturer_snapshot_avant, enregistrer_modification_produit
from decimal import Decimal


class Command(BaseCommand):
    help = 'Peuple la base de données avec des données de test réalistes'

    def handle(self, *args, **kwargs):
        self.stdout.write('Nettoyage des données existantes...')
        HistoriqueModification.objects.all().delete()
        Produit.objects.all().delete()
        Categorie.objects.all().delete()

        self.stdout.write('Création des catégories...')
        categories_data = [
            ('Informatique', 'Matériel informatique et accessoires'),
            ('Mobilier', 'Meubles et équipements de bureau'),
            ('Fournitures de bureau', 'Papeterie, stylos, classeurs...'),
            ('Électronique', 'Appareils électroniques et câbles'),
            ('Alimentaire', 'Boissons et denrées pour la pause'),
        ]
        categories = []
        for nom, desc in categories_data:
            cat = Categorie.objects.create(nom=nom, description=desc)
            categories.append(cat)
            self.stdout.write(f'  ✓ Catégorie créée : {nom}')

        self.stdout.write('Création des utilisateurs...')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@stockpro.bf', 'admin123')
            self.stdout.write('  ✓ Superutilisateur créé : admin / admin123')

        if not User.objects.filter(username='user1').exists():
            User.objects.create_user('user1', 'user1@stockpro.bf', 'user1pass')
            self.stdout.write('  ✓ Utilisateur créé : user1 / user1pass')

        admin_user = User.objects.get(username='admin')

        self.stdout.write('Création des produits...')
        produits_data = [
            # Informatique
            ('Ordinateur portable HP',      categories[0], 8,   Decimal('450000'), 3),
            ('Clavier USB Logitech',         categories[0], 25,  Decimal('15000'),  5),
            ('Souris optique sans fil',      categories[0], 3,   Decimal('12000'),  5),
            ('Écran LED 24 pouces',          categories[0], 6,   Decimal('120000'), 2),
            ('Câble HDMI 2m',               categories[0], 15,  Decimal('5000'),   5),
            ('Clé USB 32 Go',               categories[0], 2,   Decimal('8000'),   5),
            ('Disque dur externe 1 To',     categories[0], 4,   Decimal('65000'),  3),
            # Mobilier
            ('Bureau en bois 120cm',        categories[1], 5,   Decimal('85000'),  2),
            ('Chaise de bureau pivotante',  categories[1], 8,   Decimal('55000'),  3),
            ('Étagère 5 niveaux',           categories[1], 3,   Decimal('35000'),  2),
            ('Armoire métallique',          categories[1], 1,   Decimal('120000'), 1),
            ('Table de réunion',            categories[1], 2,   Decimal('200000'), 1),
            # Fournitures de bureau
            ('Ramette papier A4 80g',       categories[2], 100, Decimal('3500'),   10),
            ('Stylo bille bleu (boîte 50)', categories[2], 8,   Decimal('2500'),   5),
            ('Classeur à levier A4',        categories[2], 30,  Decimal('1500'),   10),
            ('Trombone acier (boîte 100)',  categories[2], 4,   Decimal('500'),    5),
            ('Post-it 75x75mm jaune',       categories[2], 20,  Decimal('1200'),   5),
            ('Enveloppe C4 kraft (boîte)',  categories[2], 5,   Decimal('3000'),   5),
            ('Calculatrice de bureau',      categories[2], 12,  Decimal('8500'),   3),
            # Électronique
            ('Multiprise 5 prises',         categories[3], 10,  Decimal('7500'),   4),
            ('Onduleur 600VA',              categories[3], 3,   Decimal('75000'),  2),
            ('Projecteur vidéo',            categories[3], 2,   Decimal('350000'), 1),
            ('Imprimante laser A4',         categories[3], 4,   Decimal('180000'), 2),
            ('Téléphone fixe sans fil',     categories[3], 6,   Decimal('35000'),  3),
            ('Climatiseur 9000 BTU',        categories[3], 2,   Decimal('450000'), 1),
            # Alimentaire
            ('Eau minérale 1.5L (carton)', categories[4], 12,  Decimal('5500'),   5),
            ('Café soluble 200g',           categories[4], 5,   Decimal('3500'),   3),
            ('Sucre roux 1kg',              categories[4], 3,   Decimal('1200'),   5),
            ('Thé en sachets (boîte 50)',   categories[4], 8,   Decimal('2500'),   3),
            ('Biscuits secs assortis',      categories[4], 4,   Decimal('4500'),   3),
        ]

        # Déconnexion des signaux pendant le seeding pour ne pas polluer
        # l'historique avec 30 entrées de "création initiale"
        pre_save.disconnect(capturer_snapshot_avant, sender=Produit)
        post_save.disconnect(enregistrer_modification_produit, sender=Produit)

        try:
            for i, (nom, categorie, quantite, prix, seuil) in enumerate(produits_data, 1):
                reference = f'PROD-{i:04d}'
                Produit.objects.create(
                    reference=reference,
                    nom=nom,
                    categorie=categorie,
                    quantite=quantite,
                    prix_unitaire=prix,
                    seuil_alerte=seuil,
                    ajoute_par=admin_user,
                )
                self.stdout.write(f'  ✓ {reference} — {nom} (qté: {quantite})')
        finally:
            # Reconnexion des signaux dans tous les cas (même si erreur)
            pre_save.connect(capturer_snapshot_avant, sender=Produit)
            post_save.connect(enregistrer_modification_produit, sender=Produit)

        from django.db.models import F
        nb_alertes = Produit.objects.filter(
            quantite__lte=F('seuil_alerte')
        ).count()

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Base de données peuplée avec succès !'
            f'\n   - {Categorie.objects.count()} catégories'
            f'\n   - {Produit.objects.count()} produits'
            f'\n   - {User.objects.count()} utilisateur(s)'
            f'\n   - {nb_alertes} produit(s) en alerte de stock'
            f'\n\nConnexion : admin / admin123'
        ))
