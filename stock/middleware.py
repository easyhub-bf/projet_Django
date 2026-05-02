"""
Middleware qui stocke l'utilisateur courant dans un objet local au thread.
On en a besoin pour accéder à request.user depuis les signaux Django,
qui n'ont pas accès à la requête HTTP directement.

Le nettoyage en fin de requête (finally) est essentiel pour éviter
que la valeur ne persiste entre deux requêtes dans un contexte de tests
ou de serveur multi-thread (race condition / pollution de thread-local).
"""

import threading

_local = threading.local()


def get_current_user():
    """Retourne l'utilisateur Django actuellement connecté, ou None."""
    return getattr(_local, 'user', None)


class CurrentUserMiddleware:
    """
    Middleware qui injecte l'utilisateur de la requête dans le contexte du thread.
    Nécessaire pour que les signaux post_save/pre_delete puissent savoir
    quel utilisateur a déclenché l'action.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _local.user = getattr(request, 'user', None)
        try:
            response = self.get_response(request)
        finally:
            # Nettoyage obligatoire : évite la pollution entre requêtes
            # et garantit que les tests unitaires sans requête HTTP
            # obtiennent bien None via get_current_user().
            _local.user = None
        return response
