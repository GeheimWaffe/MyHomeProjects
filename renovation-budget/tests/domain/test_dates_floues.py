"""Tests des dates floues : fin de période (RG-01) et cohérence (RG-02)."""

from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st

from budget_travaux.domain.dates_floues import (
    ANNEE_MAX,
    ANNEE_MIN,
    DateFloue,
    Precision,
)
from budget_travaux.domain.erreurs import ErreurMetier


class TestFinDePeriode:
    @pytest.mark.parametrize(
        ("saisie", "attendu"),
        [
            ({"annee": 2027}, date(2027, 12, 31)),
            ({"annee": 2027, "trimestre": 1}, date(2027, 3, 31)),
            ({"annee": 2027, "trimestre": 2}, date(2027, 6, 30)),
            ({"annee": 2027, "trimestre": 3}, date(2027, 9, 30)),
            ({"annee": 2027, "trimestre": 4}, date(2027, 12, 31)),
            ({"annee": 2027, "mois": 2}, date(2027, 2, 28)),
            ({"annee": 2028, "mois": 2}, date(2028, 2, 29)),
            ({"annee": 2027, "trimestre": 3, "mois": 8}, date(2027, 8, 31)),
            ({"annee": 2027, "mois": 9, "jour": 15}, date(2027, 9, 15)),
            ({"annee": 2028, "trimestre": 1, "mois": 2, "jour": 29}, date(2028, 2, 29)),
        ],
    )
    def test_dernier_jour_de_la_periode(self, saisie, attendu):
        assert DateFloue(**saisie).fin_de_periode() == attendu


class TestPrecision:
    @pytest.mark.parametrize(
        ("saisie", "attendue"),
        [
            ({"annee": 2027}, Precision.ANNEE),
            ({"annee": 2027, "trimestre": 3}, Precision.TRIMESTRE),
            ({"annee": 2027, "mois": 9}, Precision.MOIS),
            ({"annee": 2027, "trimestre": 3, "mois": 9}, Precision.MOIS),
            ({"annee": 2027, "mois": 9, "jour": 1}, Precision.JOUR),
        ],
    )
    def test_niveau_le_plus_fin_renseigne(self, saisie, attendue):
        assert DateFloue(**saisie).precision == attendue


class TestAffichage:
    @pytest.mark.parametrize(
        ("saisie", "attendu"),
        [
            ({"annee": 2027}, "2027"),
            ({"annee": 2027, "trimestre": 3}, "T3 2027"),
            ({"annee": 2027, "mois": 9}, "septembre 2027"),
            ({"annee": 2027, "mois": 2}, "février 2027"),
            ({"annee": 2027, "trimestre": 3, "mois": 9}, "septembre 2027"),
            ({"annee": 2027, "mois": 9, "jour": 15}, "15 septembre 2027"),
            ({"annee": 2027, "mois": 9, "jour": 1}, "1er septembre 2027"),
        ],
    )
    def test_tel_que_saisi_au_niveau_le_plus_fin(self, saisie, attendu):
        assert DateFloue(**saisie).affichage() == attendu


class TestCoherence:
    @pytest.mark.parametrize(
        ("saisie", "code"),
        [
            ({"annee": ANNEE_MIN - 1}, "date.annee_hors_limites"),
            ({"annee": ANNEE_MAX + 1}, "date.annee_hors_limites"),
            ({"annee": 27}, "date.annee_hors_limites"),
            ({"annee": 2027, "trimestre": 0}, "date.trimestre_invalide"),
            ({"annee": 2027, "trimestre": 5}, "date.trimestre_invalide"),
            ({"annee": 2027, "mois": 0}, "date.mois_invalide"),
            ({"annee": 2027, "mois": 13}, "date.mois_invalide"),
            ({"annee": 2027, "jour": 5}, "date.jour_sans_mois"),
            ({"annee": 2027, "trimestre": 3, "jour": 5}, "date.jour_sans_mois"),
            ({"annee": 2027, "trimestre": 3, "mois": 3}, "date.trimestre_incompatible_avec_mois"),
            ({"annee": 2027, "trimestre": 1, "mois": 4}, "date.trimestre_incompatible_avec_mois"),
            ({"annee": 2027, "mois": 2, "jour": 29}, "date.jour_invalide"),
            ({"annee": 2027, "mois": 4, "jour": 31}, "date.jour_invalide"),
            ({"annee": 2027, "mois": 4, "jour": 0}, "date.jour_invalide"),
        ],
    )
    def test_les_combinaisons_incoherentes_sont_refusees(self, saisie, code):
        with pytest.raises(ErreurMetier) as erreur:
            DateFloue(**saisie)
        assert erreur.value.code == code

    def test_le_message_explique_l_incompatibilite(self):
        with pytest.raises(ErreurMetier) as erreur:
            DateFloue(2027, trimestre=3, mois=3)
        assert "trimestre 1" in erreur.value.message

    @pytest.mark.parametrize("annee", ["2027", 2027.0, True, None])
    def test_l_annee_doit_etre_un_entier(self, annee):
        with pytest.raises(TypeError):
            DateFloue(annee)

    def test_un_mois_sans_trimestre_est_accepte(self):
        assert DateFloue(2027, mois=9).trimestre is None

    def test_les_dates_floues_sont_comparables_par_egalite(self):
        assert DateFloue(2027, mois=9) == DateFloue(2027, mois=9)
        assert DateFloue(2027, mois=9) != DateFloue(2027, trimestre=3, mois=9)


class TestProprietes:
    @given(st.integers(ANNEE_MIN, ANNEE_MAX), st.integers(1, 12))
    def test_la_fin_d_un_mois_est_suivie_du_premier_du_mois_suivant(self, annee, mois):
        fin = DateFloue(annee, mois=mois).fin_de_periode()
        assert fin.month == mois
        assert fin.year == annee
        # Le lendemain est bien dans un autre mois.
        assert date.fromordinal(fin.toordinal() + 1).month != mois

    @given(st.integers(ANNEE_MIN, ANNEE_MAX), st.integers(1, 4))
    def test_la_fin_d_un_trimestre_tombe_dans_ce_trimestre(self, annee, trimestre):
        fin = DateFloue(annee, trimestre=trimestre).fin_de_periode()
        assert (fin.month - 1) // 3 + 1 == trimestre

    @given(st.integers(ANNEE_MIN, ANNEE_MAX))
    def test_la_precision_croissante_ne_depasse_jamais_la_fin_de_l_annee(self, annee):
        precise = DateFloue(annee, mois=12, jour=31).fin_de_periode()
        assert precise == DateFloue(annee).fin_de_periode()
