# products/apps.py – toʻgʻri versiya
from django.apps import AppConfig

class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'products'

    def ready(self):          # bu metod class ichida boʻlishi shart
        import products.signals