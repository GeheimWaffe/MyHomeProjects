"""Tests de la configuration par variables d'environnement."""

from pathlib import Path

import pytest

from budget_travaux.config import (
    HOTE,
    NOMBRE_SAUVEGARDES_DEFAUT,
    PORT_DEFAUT,
    Configuration,
    ErreurConfiguration,
)


def charger(env: dict[str, str], accueil: Path) -> Configuration:
    return Configuration.depuis_environnement(env, accueil=accueil)


def test_valeurs_par_defaut_hors_du_depot(tmp_path):
    cfg = charger({}, tmp_path)
    assert cfg.dossier_donnees == tmp_path / ".local" / "share" / "budget-travaux"
    assert cfg.dossier_etat == tmp_path / ".local" / "state" / "budget-travaux"
    assert cfg.dossier_sauvegardes == cfg.dossier_donnees / "sauvegardes"
    assert cfg.url_base == f"sqlite:///{cfg.dossier_donnees / 'budget.db'}"
    assert cfg.port == PORT_DEFAUT == 8501
    assert cfg.nombre_sauvegardes == NOMBRE_SAUVEGARDES_DEFAUT == 30


def test_l_application_n_ecoute_que_sur_l_adresse_locale(tmp_path):
    assert charger({}, tmp_path).hote == HOTE == "127.0.0.1"
    # L'hôte n'est pas configurable : une variable éventuelle est ignorée.
    assert charger({"BUDGET_HOTE": "0.0.0.0"}, tmp_path).hote == "127.0.0.1"


def test_les_dossiers_xdg_sont_respectes(tmp_path):
    cfg = charger(
        {"XDG_DATA_HOME": str(tmp_path / "d"), "XDG_STATE_HOME": str(tmp_path / "s")}, tmp_path
    )
    assert cfg.dossier_donnees == tmp_path / "d" / "budget-travaux"
    assert cfg.dossier_etat == tmp_path / "s" / "budget-travaux"


def test_les_variables_budget_l_emportent(tmp_path):
    cfg = charger(
        {
            "BUDGET_DOSSIER_DONNEES": str(tmp_path / "donnees"),
            "BUDGET_DOSSIER_ETAT": str(tmp_path / "etat"),
            "BUDGET_DOSSIER_SAUVEGARDES": str(tmp_path / "copies"),
            "BUDGET_URL_BASE": "postgresql://localhost/budget",
            "BUDGET_PORT": "9000",
            "BUDGET_NOMBRE_SAUVEGARDES": "7",
        },
        tmp_path,
    )
    assert cfg.dossier_donnees == tmp_path / "donnees"
    assert cfg.dossier_etat == tmp_path / "etat"
    assert cfg.dossier_sauvegardes == tmp_path / "copies"
    assert cfg.url_base == "postgresql://localhost/budget"
    assert cfg.port == 9000
    assert cfg.nombre_sauvegardes == 7


def test_les_sauvegardes_suivent_le_dossier_des_donnees(tmp_path):
    cfg = charger({"BUDGET_DOSSIER_DONNEES": str(tmp_path / "donnees")}, tmp_path)
    assert cfg.dossier_sauvegardes == tmp_path / "donnees" / "sauvegardes"
    assert cfg.url_base == f"sqlite:///{tmp_path / 'donnees' / 'budget.db'}"


def test_le_tilde_est_developpe(tmp_path):
    cfg = charger({"BUDGET_DOSSIER_DONNEES": "~/mes-donnees"}, tmp_path)
    assert cfg.dossier_donnees == Path.home() / "mes-donnees"


def test_les_valeurs_vides_sont_ignorees(tmp_path):
    cfg = charger({"BUDGET_PORT": "", "BUDGET_URL_BASE": "  "}, tmp_path)
    assert cfg.port == 8501
    assert cfg.url_base.startswith("sqlite:///")


@pytest.mark.parametrize(
    ("nom", "valeur"),
    [
        ("BUDGET_PORT", "abc"),
        ("BUDGET_PORT", "0"),
        ("BUDGET_PORT", "70000"),
        ("BUDGET_NOMBRE_SAUVEGARDES", "0"),
        ("BUDGET_NOMBRE_SAUVEGARDES", "beaucoup"),
    ],
)
def test_les_valeurs_inutilisables_sont_refusees(tmp_path, nom, valeur):
    with pytest.raises(ErreurConfiguration):
        charger({nom: valeur}, tmp_path)
