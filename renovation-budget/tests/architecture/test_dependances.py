"""La règle de dépendance de l'architecture est vérifiée automatiquement.

Les contrats sont déclarés dans `pyproject.toml` (section `tool.importlinter`) : le domaine
ne dépend de rien d'extérieur, les services ne connaissent ni les adaptateurs ni l'IHM, etc.
Une violation fait échouer ce test.
"""

import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]


def test_la_regle_de_dependance_est_respectee():
    resultat = subprocess.run(
        [
            sys.executable,
            "-c",
            "from importlinter.cli import lint_imports_command as commande; commande()",
        ],
        cwd=RACINE,
        env={**os.environ, "PYTHONPATH": str(RACINE / "src")},
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultat.returncode == 0, resultat.stdout + resultat.stderr
