/**
 * StockPro — Script JavaScript personnalisé
 * Gestion des interactions côté client : modal de suppression,
 * auto-fermeture des messages flash, confirmation, etc.
 */

document.addEventListener('DOMContentLoaded', function () {

    // ── 1. Auto-fermeture des messages flash après 4 secondes ──────────────
    const alertes = document.querySelectorAll('.alert.alert-dismissible');
    alertes.forEach(function (alerte) {
        setTimeout(function () {
            // On utilise l'API Bootstrap pour fermer proprement
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alerte);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 4500);
    });

    // ── 2. Modal de confirmation de suppression (liste produits) ────────────
    // Quand on clique sur un bouton "Supprimer" dans le tableau,
    // on récupère le nom du produit et l'URL de suppression pour les
    // injecter dans le modal de confirmation.
    const boutonsSuppression = document.querySelectorAll('.btn-supprimer');
    const nomProduitModal = document.getElementById('nomProduitModal');
    const formSupprimer = document.getElementById('formSupprimer');

    boutonsSuppression.forEach(function (btn) {
        btn.addEventListener('click', function () {
            const nom = this.getAttribute('data-nom');
            const url = this.getAttribute('data-url');

            if (nomProduitModal) nomProduitModal.textContent = nom;
            if (formSupprimer) formSupprimer.setAttribute('action', url);
        });
    });

    // ── 3. Confirmation avant soumission du formulaire de suppression ───────
    // Double sécurité sur la page de suppression dédiée (product_confirm_delete)
    const formConfirmDelete = document.querySelector('form[data-confirm]');
    if (formConfirmDelete) {
        formConfirmDelete.addEventListener('submit', function (e) {
            const message = this.getAttribute('data-confirm') ||
                'Confirmer la suppression ?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    }

    // ── 4. Mise en évidence du lien actif dans la navbar ───────────────────
    // On ajoute la classe "active" sur le lien dont le href correspond
    // exactement à l'URL courante (pour les liens sans template tag Django)
    const liensNav = document.querySelectorAll('.navbar-nav .nav-link');
    const urlCourante = window.location.pathname;
    liensNav.forEach(function (lien) {
        if (lien.getAttribute('href') === urlCourante) {
            lien.classList.add('active');
        }
    });

    // ── 5. Prévisualisation de la valeur du stock dans le formulaire ────────
    // Sur la page d'ajout/modification d'un produit, on calcule la valeur
    // totale du stock (quantité × prix) en temps réel.
    const inputQuantite  = document.getElementById('id_quantite');
    const inputPrix      = document.getElementById('id_prix_unitaire');

    if (inputQuantite && inputPrix) {
        function majValeurStock() {
            const qte  = parseFloat(inputQuantite.value) || 0;
            const prix = parseFloat(inputPrix.value)     || 0;
            const valeur = qte * prix;
            const zone = document.getElementById('preview-valeur-stock');
            if (zone) {
                zone.textContent = valeur.toLocaleString('fr-FR') + ' FCFA';
                zone.classList.toggle('text-danger', valeur === 0);
                zone.classList.toggle('text-success', valeur > 0);
            }
        }
        inputQuantite.addEventListener('input', majValeurStock);
        inputPrix.addEventListener('input', majValeurStock);
    }

    // ── 6. Tooltips Bootstrap (activation globale) ──────────────────────────
    const tooltipElements = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipElements.forEach(function (el) {
        new bootstrap.Tooltip(el, { trigger: 'hover' });
    });

    // ── 7. Fermeture automatique de la sidebar sur mobile ───────────────────
    // Quand on clique sur un lien de la navbar sur mobile, on ferme le menu
    const navLinks = document.querySelectorAll('.navbar-collapse .nav-link');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    if (navbarCollapse) {
        navLinks.forEach(function (lien) {
            lien.addEventListener('click', function () {
                const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse);
                if (bsCollapse && navbarCollapse.classList.contains('show')) {
                    bsCollapse.hide();
                }
            });
        });
    }

});
