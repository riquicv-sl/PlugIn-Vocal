"""Corre todas las referencias del proyecto. Sale con código 1 si alguna falla (sirve para la integración continua)."""
import subprocess, sys, os
aqui = os.path.dirname(os.path.abspath(__file__))
archivos = ["afinar_escala.py", "coros_armonia.py", "limpiar_mezcla.py", "consola_nolineal.py",
            "mezcla_dinamica.py", "clonar_dataset.py", "estilo_cliente.py", "sincronizar_dtw.py", "afinar_editor.py", "prueba_schema.py"]
fallas = 0
for f in archivos:
    r = subprocess.run([sys.executable, f], cwd=aqui, capture_output=True, text=True)
    estado = "OK " if r.returncode == 0 else "FALLA"
    print(f"{estado} {f:24s} {(r.stdout.strip() or r.stderr.strip().splitlines()[-1])[:70]}")
    fallas += r.returncode != 0
# Referencia de grabación (JavaScript): requiere Node
import shutil
if shutil.which("node"):
    r = subprocess.run(["node", "prueba_grabar.mjs"], cwd=aqui, capture_output=True, text=True)
    print(f"{'OK ' if r.returncode == 0 else 'FALLA'} {'prueba_grabar.mjs':24s} {(r.stdout.strip() or r.stderr.strip())[:70]}")
    fallas += r.returncode != 0
else:
    print("AVISO prueba_grabar.mjs no se corrió: falta Node")
sys.exit(1 if fallas else 0)
