"""Intercambio JSON con SWI-Prolog."""
import json
import os
from pathlib import Path
import shutil
import subprocess

RAIZ = Path(__file__).resolve().parent


class ErrorKori(RuntimeError):
    pass


class ClienteProlog:
    def __init__(self, diario=None):
        configurado = os.environ.get("KORI_SWIPL")
        encontrado = configurado or shutil.which("swipl")
        if not encontrado and os.name == "nt":
            candidato = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "swipl/bin/swipl.exe"
            if candidato.is_file():
                encontrado = candidato
        if not encontrado:
            raise ErrorKori("Instala SWI-Prolog y agrega swipl al PATH o configura KORI_SWIPL.")

        self.ejecutable = encontrado
        carpeta = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local/share")
        self.diario = Path(diario or carpeta / "KORI_PD1" / "conocimiento.db").resolve()
        try:
            self.diario.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise ErrorKori(f"No se pudo preparar el archivo de aprendizaje: {error}") from error

    def pedir(self, accion, **campos):
        comando = [
            self.ejecutable, "-q", "-f", "none", "-s", str(RAIZ / "prolog/api.pl"),
            "--", str(self.diario),
        ]
        try:
            proceso = subprocess.run(
                comando, input=json.dumps({"accion": accion, **campos}, ensure_ascii=False),
                capture_output=True, encoding="utf-8", timeout=15, check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ErrorKori(f"No se pudo ejecutar SWI-Prolog: {error}") from error

        if proceso.returncode:
            raise ErrorKori(proceso.stderr.strip() or "SWI-Prolog terminó con un error.")
        try:
            respuesta = json.loads(proceso.stdout)
        except ValueError as error:
            raise ErrorKori(proceso.stderr.strip() or "SWI-Prolog devolvió una respuesta inválida.") from error
        if not respuesta["ok"]:
            raise ErrorKori(respuesta["error"])
        return respuesta["datos"]
