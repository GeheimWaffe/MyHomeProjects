"""Erreurs métier typées.

Une violation de règle de gestion lève une ``ErreurMetier`` : un code stable (pour les tests et
pour l'IHM), un message lisible en français et des éléments de contexte.
"""

from __future__ import annotations

from typing import Any


class ErreurMetier(Exception):  # noqa: N818 - le nom fait partie du vocabulaire métier
    """Violation d'une règle de gestion."""

    def __init__(self, code: str, message: str, **details: Any) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details

    def __repr__(self) -> str:
        return f"ErreurMetier(code={self.code!r}, message={self.message!r})"
