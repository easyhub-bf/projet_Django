#!/usr/bin/env python
"""
Point d'entrée principal pour les commandes de gestion Django.
Utilisation : python manage.py <commande>
"""

import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion_stock.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django ne semble pas installé. Vérifiez votre environnement virtuel "
            "et relancez : pip install -r requirements.txt"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
