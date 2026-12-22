"""Tests du module `argent` : arrondi et calcul du TTC ligne par ligne (RG-15)."""

from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from budget_travaux.domain.argent import (
    SANS_MONTANT,
    Montants,
    additionner,
    arrondir,
    calculer_ligne,
    decimal_depuis,
)


def d(valeur: str) -> Decimal:
    return Decimal(valeur)


class TestDecimalDepuis:
    def test_accepte_texte_entier_et_decimal(self):
        assert decimal_depuis("12.5") == d("12.5")
        assert decimal_depuis(3) == d("3")
        assert decimal_depuis(d("1.10")) == d("1.10")

    @pytest.mark.parametrize("valeur", [1.5, 0.1, True])
    def test_refuse_les_flottants_et_les_booleens(self, valeur):
        with pytest.raises(TypeError):
            decimal_depuis(valeur)

    def test_refuse_un_texte_illisible(self):
        with pytest.raises(ValueError):
            decimal_depuis("douze")

    @pytest.mark.parametrize("valeur", ["NaN", "Infinity", "-Infinity"])
    def test_refuse_les_valeurs_non_finies(self, valeur):
        with pytest.raises(ValueError):
            decimal_depuis(valeur)


class TestArrondir:
    @pytest.mark.parametrize(
        ("brut", "attendu"),
        [
            ("0.004", "0.00"),
            ("0.005", "0.01"),
            ("0.014", "0.01"),
            ("0.015", "0.02"),
            ("1.005", "1.01"),
            ("2.675", "2.68"),
            ("-0.004", "0.00"),
            ("-0.005", "-0.01"),
            ("-0.015", "-0.02"),
            ("12", "12.00"),
            ("12.3", "12.30"),
        ],
    )
    def test_au_centime_le_plus_proche_demi_en_s_eloignant_de_zero(self, brut, attendu):
        assert arrondir(d(brut)) == d(attendu)
        assert str(arrondir(d(brut))) == attendu

    def test_pas_de_zero_negatif(self):
        assert str(arrondir(d("-0.004"))) == "0.00"


class TestCalculerLigne:
    def test_cas_simple(self):
        assert calculer_ligne(1, "100.00", "20") == Montants(d("100.00"), d("20.00"), d("120.00"))

    def test_remise_prix_unitaire_negatif(self):
        assert calculer_ligne(1, "-100.00", "20") == Montants(
            d("-100.00"), d("-20.00"), d("-120.00")
        )

    def test_le_ht_est_arrondi_avant_la_tva(self):
        # 2,5 x 10,01 = 25,025 -> HT 25,03 ; TVA 10 % de 25,03 = 2,503 -> 2,50
        assert calculer_ligne("2.5", "10.01", "10") == Montants(
            d("25.03"), d("2.50"), d("27.53")
        )

    def test_la_tva_arrondit_le_demi_centime_vers_le_haut(self):
        # TVA 10 % de 0,05 = 0,005 -> 0,01
        assert calculer_ligne(1, "0.05", "10") == Montants(d("0.05"), d("0.01"), d("0.06"))

    def test_taux_decimal(self):
        assert calculer_ligne(1, "1000.00", "5.5") == Montants(
            d("1000.00"), d("55.00"), d("1055.00")
        )
        # 19,99 x 5,5 % = 1,09945 -> 1,10
        assert calculer_ligne(1, "19.99", "5.5") == Montants(d("19.99"), d("1.10"), d("21.09"))

    def test_accepte_des_textes(self):
        assert calculer_ligne("2", "10.00", "20").ht == d("20.00")

    def test_refuse_les_flottants(self):
        with pytest.raises(TypeError):
            calculer_ligne(1.5, "10.00", "20")


class TestAdditionner:
    def test_aucune_ligne(self):
        assert additionner([]) == SANS_MONTANT

    def test_somme_de_lignes(self):
        total = additionner([calculer_ligne(1, "100.00", "20"), calculer_ligne(1, "50.00", "10")])
        assert total == Montants(d("150.00"), d("25.00"), d("175.00"))

    def test_le_ttc_se_calcule_ligne_par_ligne_et_non_sur_le_total(self):
        # Deux lignes de 0,05 HT à 10 % : chacune a 0,01 de TVA (0,005 arrondi vers le haut).
        # Sur le total (0,10 HT), la TVA serait de 0,01. Ligne par ligne, elle est de 0,02 (RG-15).
        total = additionner([calculer_ligne(1, "0.05", "10"), calculer_ligne(1, "0.05", "10")])
        assert total.tva == d("0.02")
        assert total.ttc == d("0.12")


montants = st.decimals(min_value=d("-100000"), max_value=d("100000"), places=2)
quantites = st.decimals(min_value=d("0.01"), max_value=d("1000"), places=2)
taux = st.decimals(min_value=d("0"), max_value=d("30"), places=2)
tres_precis = st.decimals(min_value=d("-1000000"), max_value=d("1000000"), places=6)


class TestProprietes:
    @given(tres_precis)
    def test_arrondir_est_idempotent(self, x):
        assert arrondir(arrondir(x)) == arrondir(x)

    @given(tres_precis)
    def test_l_erreur_d_arrondi_ne_depasse_pas_un_demi_centime(self, x):
        assert abs(arrondir(x) - x) <= d("0.005")

    @given(tres_precis)
    def test_l_arrondi_est_symetrique(self, x):
        assert arrondir(-x) == -arrondir(x)

    @given(quantites, montants, taux)
    def test_le_ttc_d_une_ligne_est_ht_plus_tva(self, q, pu, t):
        ligne = calculer_ligne(q, pu, t)
        assert ligne.ttc == ligne.ht + ligne.tva

    @given(quantites, montants, taux)
    def test_les_montants_ont_deux_decimales(self, q, pu, t):
        ligne = calculer_ligne(q, pu, t)
        for valeur in (ligne.ht, ligne.tva, ligne.ttc):
            assert valeur == arrondir(valeur)

    @given(st.lists(st.tuples(quantites, montants, taux), max_size=20))
    def test_le_total_est_la_somme_des_lignes(self, lignes):
        calculees = [calculer_ligne(q, pu, t) for q, pu, t in lignes]
        total = additionner(calculees)
        assert total.ht == sum((c.ht for c in calculees), d("0.00"))
        assert total.tva == sum((c.tva for c in calculees), d("0.00"))
        assert total.ttc == total.ht + total.tva
