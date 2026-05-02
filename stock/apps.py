"""
Configuration de l'application stock.
On y enregistre les signaux dans la méthode ready() pour s'assurer
qu'ils sont bien chargés au démarrage du serveur Django.
"""

from django.apps import AppConfig


class StockConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'stock'
    verbose_name = 'Gestion du Stock'

    def ready(self):
        # Import intentionnel : l'importation de stock.signals suffit à
        # enregistrer les signaux pre_save / post_save / pre_delete auprès
        # de Django. Cet import ne doit pas être retiré.
        import stock.signals  # noqa: F401
