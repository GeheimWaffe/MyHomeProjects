"""Montants et arrondis.

Ce module est le **seul endroit** qui décide de la politique d'arrondi (RG-15) :

- tout montant est un ``Decimal``, jamais un nombre flottant ;
- l'arrondi se fait au centime le plus proche, le demi-centime s'arrondissant en s'éloignant de
  zéro (une remise de -0,005 devient -0,01) ;
- le TTC se calcule **ligne par ligne** : HT de la ligne arrondi, TVA de la ligne arrondie,
  TTC de la ligne = HT + TVA. Le TTC d'un devis est la somme des TTC de ses lignes.

Les taux de TVA sont exprimés en pourcentage (par exemple ``10`` ou ``5.5``).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENTIME = Decimal("0.01")
ZERO = Decimal("0.00")

Nombre = Decimal | int | str


def decimal_depuis(valeur: Nombre) -> Decimal:
    """Convertit une valeur en ``Decimal`` exact. Les nombres flottants sont refusés."""
    if isinstance(valeur, bool | float):
        raise TypeError(
            "Les montants ne sont jamais des nombres flottants : "
            "utiliser un Decimal, un entier ou un texte."
        )
    if isinstance(valeur, Decimal):
        resultat = valeur
    else:
        try:
            resultat = Decimal(valeur)
        except InvalidOperation as erreur:
            raise ValueError(f"Montant illisible : {valeur!r}") from erreur
    if not resultat.is_finite():
        raise ValueError(f"Montant non fini : {valeur!r}")
    return resultat


def arrondir(montant: Decimal) -> Decimal:
    """Arrondit au centime le plus proche, le demi-centime s'éloignant de zéro."""
    resultat = montant.quantize(CENTIME, rounding=ROUND_HALF_UP)
    # Évite l'affichage d'un « -0.00 ».
    return ZERO if resultat.is_zero() else resultat


@dataclass(frozen=True)
class Montants:
    """HT, TVA et TTC d'une ligne ou d'un ensemble de lignes."""

    ht: Decimal
    tva: Decimal
    ttc: Decimal


SANS_MONTANT = Montants(ZERO, ZERO, ZERO)


def calculer_ligne(quantite: Nombre, prix_unitaire_ht: Nombre, taux_tva: Nombre) -> Montants:
    """Calcule les montants d'une ligne (RG-15).

    Le prix unitaire est signé : une remise a un prix unitaire négatif.
    """
    ht = arrondir(decimal_depuis(quantite) * decimal_depuis(prix_unitaire_ht))
    tva = arrondir((ht * decimal_depuis(taux_tva)).scaleb(-2))
    return Montants(ht=ht, tva=tva, ttc=ht + tva)


def additionner(montants: Iterable[Montants]) -> Montants:
    """Somme de lignes : le total est la somme des montants déjà arrondis de chaque ligne."""
    ht = tva = ttc = ZERO
    for ligne in montants:
        ht += ligne.ht
        tva += ligne.tva
        ttc += ligne.ttc
    return Montants(ht=ht, tva=tva, ttc=ttc)
