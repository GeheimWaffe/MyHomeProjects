"""Dates à précision variable (RG-01, RG-02).

Une date floue est une année, éventuellement affinée par un trimestre, un mois ou un jour.
L'**affichage** reste tel que saisi ; pour les **calculs**, la date est ramenée à la **fin de
la période** (« 2027, T3 » devient le 30/09/2027).

Règles de cohérence (RG-02) : pas de jour sans mois, pas de trimestre incompatible avec le mois
saisi, jour existant dans le mois. Un mois peut être saisi sans trimestre.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from .erreurs import ErreurMetier

ANNEE_MIN = 2000
ANNEE_MAX = 2100

_MOIS = (
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
)


class Precision(StrEnum):
    ANNEE = "annee"
    TRIMESTRE = "trimestre"
    MOIS = "mois"
    JOUR = "jour"


def _exiger_entier(valeur: object, nom: str) -> None:
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise TypeError(f"{nom} doit être un entier, reçu {valeur!r}")


@dataclass(frozen=True)
class DateFloue:
    annee: int
    trimestre: int | None = None
    mois: int | None = None
    jour: int | None = None

    def __post_init__(self) -> None:
        _exiger_entier(self.annee, "annee")
        for nom in ("trimestre", "mois", "jour"):
            valeur = getattr(self, nom)
            if valeur is not None:
                _exiger_entier(valeur, nom)

        if not ANNEE_MIN <= self.annee <= ANNEE_MAX:
            raise ErreurMetier(
                "date.annee_hors_limites",
                f"L'année doit être comprise entre {ANNEE_MIN} et {ANNEE_MAX}.",
                annee=self.annee,
            )
        if self.trimestre is not None and not 1 <= self.trimestre <= 4:
            raise ErreurMetier(
                "date.trimestre_invalide",
                "Le trimestre doit être compris entre 1 et 4.",
                trimestre=self.trimestre,
            )
        if self.mois is not None and not 1 <= self.mois <= 12:
            raise ErreurMetier(
                "date.mois_invalide",
                "Le mois doit être compris entre 1 et 12.",
                mois=self.mois,
            )
        if self.jour is not None and self.mois is None:
            raise ErreurMetier(
                "date.jour_sans_mois",
                "Un jour ne peut pas être saisi sans mois.",
                jour=self.jour,
            )
        if self.trimestre is not None and self.mois is not None:
            trimestre_du_mois = (self.mois - 1) // 3 + 1
            if trimestre_du_mois != self.trimestre:
                raise ErreurMetier(
                    "date.trimestre_incompatible_avec_mois",
                    f"Le mois de {_MOIS[self.mois - 1]} appartient au trimestre "
                    f"{trimestre_du_mois}, pas au trimestre {self.trimestre}.",
                    trimestre=self.trimestre,
                    mois=self.mois,
                )
        if self.jour is not None and self.mois is not None:
            dernier_jour = calendar.monthrange(self.annee, self.mois)[1]
            if not 1 <= self.jour <= dernier_jour:
                raise ErreurMetier(
                    "date.jour_invalide",
                    f"Le jour doit être compris entre 1 et {dernier_jour} "
                    f"pour {_MOIS[self.mois - 1]} {self.annee}.",
                    jour=self.jour,
                    mois=self.mois,
                    annee=self.annee,
                )

    @property
    def precision(self) -> Precision:
        """La précision effective : le niveau le plus fin renseigné."""
        if self.jour is not None:
            return Precision.JOUR
        if self.mois is not None:
            return Precision.MOIS
        if self.trimestre is not None:
            return Precision.TRIMESTRE
        return Precision.ANNEE

    def fin_de_periode(self) -> date:
        """Date utilisée pour les calculs : le dernier jour de la période saisie (RG-01)."""
        if self.jour is not None and self.mois is not None:
            return date(self.annee, self.mois, self.jour)
        if self.mois is not None:
            return date(self.annee, self.mois, calendar.monthrange(self.annee, self.mois)[1])
        if self.trimestre is not None:
            dernier_mois = self.trimestre * 3
            return date(
                self.annee, dernier_mois, calendar.monthrange(self.annee, dernier_mois)[1]
            )
        return date(self.annee, 12, 31)

    def affichage(self) -> str:
        """Texte tel que saisi, au niveau de précision le plus fin."""
        if self.jour is not None and self.mois is not None:
            jour = "1er" if self.jour == 1 else str(self.jour)
            return f"{jour} {_MOIS[self.mois - 1]} {self.annee}"
        if self.mois is not None:
            return f"{_MOIS[self.mois - 1]} {self.annee}"
        if self.trimestre is not None:
            return f"T{self.trimestre} {self.annee}"
        return str(self.annee)
