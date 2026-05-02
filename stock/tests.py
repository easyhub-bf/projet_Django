"""
Tests unitaires de l'application stock.
On teste ici les modèles, les vues CRUD, la recherche, l'export CSV
et les fonctionnalités d'authentification.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Produit, Categorie


class CategorieModelTest(TestCase):
    """Tests du modèle Categorie."""

    def setUp(self):
        self.categorie = Categorie.objects.create(
            nom='Informatique',
            description='Matériel et accessoires informatiques'
        )

    def test_str_representation(self):
        self.assertEqual(str(self.categorie), 'Informatique')

    def test_nombre_produits_vide(self):
        self.assertEqual(self.categorie.nombre_produits, 0)

    def test_nombre_produits_apres_ajout(self):
        Produit.objects.create(
            reference='PROD-0001',
            nom='Clavier',
            categorie=self.categorie,
            quantite=10,
            prix_unitaire=Decimal('15000.00')
        )
        self.assertEqual(self.categorie.nombre_produits, 1)


class ProduitModelTest(TestCase):
    """Tests du modèle Produit — propriétés métier."""

    def setUp(self):
        self.categorie = Categorie.objects.create(nom='Fournitures')
        self.produit = Produit.objects.create(
            reference='PROD-0001',
            nom='Stylo bille',
            categorie=self.categorie,
            quantite=10,
            prix_unitaire=Decimal('250.00'),
            seuil_alerte=5
        )

    def test_str_representation(self):
        self.assertEqual(str(self.produit), 'PROD-0001 — Stylo bille')

    def test_produit_pas_en_alerte_quand_stock_suffisant(self):
        self.assertFalse(self.produit.en_alerte)

    def test_produit_en_alerte_quand_quantite_egale_seuil(self):
        self.produit.quantite = 5
        self.produit.save()
        self.assertTrue(self.produit.en_alerte)

    def test_produit_en_alerte_quand_quantite_inferieure_au_seuil(self):
        self.produit.quantite = 2
        self.produit.save()
        self.assertTrue(self.produit.en_alerte)

    def test_valeur_stock_calcul_correct(self):
        # 10 unités * 250 FCFA = 2500 FCFA
        self.assertEqual(self.produit.valeur_stock, Decimal('2500.00'))

    def test_valeur_stock_zero_quand_rupture(self):
        self.produit.quantite = 0
        self.produit.save()
        self.assertEqual(self.produit.valeur_stock, Decimal('0.00'))

    def test_reference_unique(self):
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Produit.objects.create(
                reference='PROD-0001',  # déjà utilisée
                nom='Autre produit',
                quantite=5,
                prix_unitaire=Decimal('100.00')
            )


class ProduitCRUDViewTest(TestCase):
    """Tests des vues CRUD pour les produits."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='etudiant',
            password='motdepasse2024',
            email='etudiant@test.com'
        )
        self.categorie = Categorie.objects.create(nom='Test')
        self.produit = Produit.objects.create(
            reference='PROD-0001',
            nom='Produit de test',
            categorie=self.categorie,
            quantite=20,
            prix_unitaire=Decimal('1000.00'),
            seuil_alerte=5
        )

    def test_liste_produits_redirige_si_non_connecte(self):
        """Un visiteur anonyme doit être redirigé vers la page de connexion."""
        response = self.client.get(reverse('produit_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/connexion/', response.url)

    def test_liste_produits_accessible_si_connecte(self):
        self.client.login(username='etudiant', password='motdepasse2024')
        response = self.client.get(reverse('produit_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Produit de test')

    def test_detail_produit_accessible(self):
        self.client.login(username='etudiant', password='motdepasse2024')
        response = self.client.get(
            reverse('produit_detail', kwargs={'pk': self.produit.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_creation_produit_succes(self):
        self.client.login(username='etudiant', password='motdepasse2024')
        nb_avant = Produit.objects.count()
        data = {
            'reference': 'PROD-0099',
            'nom': 'Nouveau produit',
            'categorie': self.categorie.pk,
            'quantite': 50,
            'prix_unitaire': '500.00',
            'seuil_alerte': 5,
        }
        response = self.client.post(reverse('produit_create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Produit.objects.count(), nb_avant + 1)
        self.assertTrue(Produit.objects.filter(reference='PROD-0099').exists())

    def test_creation_produit_anonyme_redirige(self):
        """Un utilisateur non connecté ne peut pas créer de produit."""
        data = {
            'reference': 'PROD-0099',
            'nom': 'Tentative non autorisée',
            'quantite': 10,
            'prix_unitaire': '500.00',
            'seuil_alerte': 5,
        }
        response = self.client.post(reverse('produit_create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertNotIn('Tentative non autorisée',
                         [p.nom for p in Produit.objects.all()])

    def test_modification_produit_succes(self):
        self.client.login(username='etudiant', password='motdepasse2024')
        data = {
            'reference': 'PROD-0001',
            'nom': 'Produit modifié',
            'categorie': self.categorie.pk,
            'quantite': 30,
            'prix_unitaire': '1200.00',
            'seuil_alerte': 5,
        }
        response = self.client.post(
            reverse('produit_update', kwargs={'pk': self.produit.pk}),
            data
        )
        self.assertEqual(response.status_code, 302)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.nom, 'Produit modifié')
        self.assertEqual(self.produit.quantite, 30)

    def test_suppression_produit_succes(self):
        self.client.login(username='etudiant', password='motdepasse2024')
        pk = self.produit.pk
        response = self.client.post(
            reverse('produit_delete', kwargs={'pk': pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Produit.objects.filter(pk=pk).exists())


class SearchFilterTest(TestCase):
    """Tests de la recherche et du filtrage dans la liste des produits."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testeur', password='pass12345'
        )
        self.client.login(username='testeur', password='pass12345')

        self.cat_info = Categorie.objects.create(nom='Informatique')
        self.cat_bureau = Categorie.objects.create(nom='Bureau')

        Produit.objects.create(
            reference='PROD-0001', nom='Clavier USB', categorie=self.cat_info,
            quantite=15, prix_unitaire=Decimal('12000.00')
        )
        Produit.objects.create(
            reference='PROD-0002', nom='Souris optique', categorie=self.cat_info,
            quantite=3, prix_unitaire=Decimal('8000.00'), seuil_alerte=5
        )
        Produit.objects.create(
            reference='PROD-0003', nom='Stylo bille', categorie=self.cat_bureau,
            quantite=50, prix_unitaire=Decimal('250.00')
        )

    def test_recherche_par_nom(self):
        response = self.client.get(reverse('produit_list') + '?q=clavier')
        self.assertContains(response, 'Clavier USB')
        self.assertNotContains(response, 'Souris optique')

    def test_recherche_vide_affiche_tout(self):
        response = self.client.get(reverse('produit_list'))
        self.assertContains(response, 'Clavier USB')
        self.assertContains(response, 'Souris optique')
        self.assertContains(response, 'Stylo bille')

    def test_filtre_par_categorie(self):
        response = self.client.get(
            reverse('produit_list') + f'?categorie={self.cat_bureau.pk}'
        )
        self.assertContains(response, 'Stylo bille')
        self.assertNotContains(response, 'Clavier USB')

    def test_filtre_stock_faible(self):
        response = self.client.get(reverse('produit_list') + '?en_alerte=on')
        # Seule la souris a quantite=3 <= seuil_alerte=5
        self.assertContains(response, 'Souris optique')
        self.assertNotContains(response, 'Clavier USB')


class ExportCSVTest(TestCase):
    """Tests de la fonctionnalité d'export CSV."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='exporteur', password='pass12345'
        )
        self.client.login(username='exporteur', password='pass12345')
        cat = Categorie.objects.create(nom='Électronique')
        Produit.objects.create(
            reference='PROD-0001', nom='Écran LED', categorie=cat,
            quantite=5, prix_unitaire=Decimal('85000.00')
        )

    def test_export_retourne_content_type_csv(self):
        response = self.client.get(reverse('export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])

    def test_export_contient_en_tetes(self):
        response = self.client.get(reverse('export_csv'))
        contenu = response.content.decode('utf-8-sig')  # utf-8-sig gère le BOM
        self.assertIn('Référence', contenu)
        self.assertIn('Nom du produit', contenu)
        self.assertIn('Quantité en stock', contenu)

    def test_export_contient_les_produits(self):
        response = self.client.get(reverse('export_csv'))
        contenu = response.content.decode('utf-8-sig')
        self.assertIn('PROD-0001', contenu)
        self.assertIn('Écran LED', contenu)

    def test_export_inaccessible_sans_connexion(self):
        self.client.logout()
        response = self.client.get(reverse('export_csv'))
        self.assertEqual(response.status_code, 302)


class AuthenticationTest(TestCase):
    """Tests du système d'authentification."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='utilisateur1',
            password='monMotDePasse2024',
            email='utilisateur1@example.com'
        )

    def test_connexion_succes(self):
        response = self.client.post(reverse('login'), {
            'username': 'utilisateur1',
            'password': 'monMotDePasse2024'
        })
        # Redirection vers le dashboard après connexion réussie
        self.assertEqual(response.status_code, 302)

    def test_connexion_mauvais_mot_de_passe(self):
        response = self.client.post(reverse('login'), {
            'username': 'utilisateur1',
            'password': 'mauvais_mdp'
        })
        # On reste sur la page de connexion (pas de redirection)
        self.assertEqual(response.status_code, 200)

    def test_deconnexion_redirige(self):
        self.client.login(username='utilisateur1', password='monMotDePasse2024')
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)

    def test_inscription_cree_un_utilisateur(self):
        nb_avant = User.objects.count()
        response = self.client.post(reverse('register'), {
            'username': 'nouvel_utilisateur',
            'email': 'nouvel@example.com',
            'first_name': 'Jean',
            'last_name': 'Dupont',
            'password1': 'Str0ngPass2024!',
            'password2': 'Str0ngPass2024!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.count(), nb_avant + 1)
        self.assertTrue(User.objects.filter(username='nouvel_utilisateur').exists())

    def test_dashboard_inaccessible_sans_connexion(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/connexion/', response.url)
