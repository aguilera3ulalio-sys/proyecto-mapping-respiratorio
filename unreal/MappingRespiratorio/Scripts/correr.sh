#!/bin/zsh
# Abre Unreal 5.5 con uno de los scripts de Python de esta carpeta y espera a que termine.
#   ./correr.sh crear_escena.py   arma la escena (importa, materiales, nivel, secuencia)
#   ./correr.sh renderizar.py     renderiza la secuencia a JPG en Saved/Render
#
# En esta Mac Unreal truena al cerrarse (despues de guardar todo) y su ventana de
# reporte de error deja el proceso colgado; aqui la cierro sola.
UE="/Users/Shared/Epic Games/UE_5.5/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
PROYECTO="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPT="$PROYECTO/Scripts/$1"

# crear_escena termina de un jalon; renderizar trabaja en segundo plano y necesita
# que el editor siga abierto, por eso usa -ExecCmds en lugar de -ExecutePythonScript
if [[ "$1" == "renderizar.py" ]]; then
  "$UE" "$PROYECTO/MappingRespiratorio.uproject" -ExecCmds="py $SCRIPT" -nosplash >/dev/null 2>&1 &
else
  "$UE" "$PROYECTO/MappingRespiratorio.uproject" -ExecutePythonScript="$SCRIPT" -nosplash >/dev/null 2>&1 &
fi
PID=$!
while kill -0 $PID 2>/dev/null; do
  pkill -f CrashReportClient 2>/dev/null
  sleep 5
done
pkill -f CrashReportClient 2>/dev/null
grep -E "\[Respiracion\]|LogPython: Error" ~/Library/Logs/"Unreal Engine"/MappingRespiratorioEditor/MappingRespiratorio.log | sed 's/.*LogPython: //'
