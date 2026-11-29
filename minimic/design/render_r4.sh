#!/bin/bash
# Liebling R4MIC (D7): gera os renders (uma ponta com espuma E1, a outra sem). Rodar depois de posiciona_r4.py, luva_e1.py e do glb/mapas.
#   bash minimic/design/render_r4.sh [largura] [amostras]
set -e
P="$(cd "$(dirname "$0")/.." && pwd)"
BL="${BLENDER:-C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe}"
PY="${CQPY:-C:/Users/julia/.venvs/cadquery/Scripts/python.exe}"
W="${1:-2400}"; S="${2:-64}"
T="$P/design/img/r4/_tmp"; mkdir -p "$T/im72" "$T/mapas"
KICAD="C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
"$KICAD" pcb export glb --force --subst-models --include-pads --include-silkscreen --include-soldermask -o "$P/pcb/build/r4/liebling_r4.glb" "$P/pcb/kicad_r4/liebling_r4.kicad_pcb"
"$BL" -b --python "$P/design/render_realista/dump_layer.py" -- "$P/pcb/build/r4/liebling_r4.glb" "$T/layers.json" > /dev/null
python "$P/design/render_realista/mapas_r4.py" "$P/design/arte_d7.json" "$T/layers.json" "$T/mapas"
# STEP da Infineon (fora do repositorio): IM72_STEP aponta para o .stp que o J tem; sem ele o MEMS fica como esta nas pastas (caixa do GLB)
if [ -n "$IM72_STEP" ] && [ -f "$IM72_STEP" ]; then "$PY" -I "$P/design/render_realista/step_im72.py" "$IM72_STEP" "$T/im72" > /dev/null; fi
export POSES="$P/pcb/build/r4/posicionamento_r4.json" IM72="$T/im72" LUVA="$P/design/img/luva_e1.stl" KEY=1.2e6 EM=2.2
for v in ${VIEWS:-top persp rear close}; do
  VIEW=$v "$BL" -b --python "$P/design/render_realista/cena_r4.py" -- "$P/pcb/build/r4/liebling_r4.glb" "$T/mapas" "$P/design/img/r4/r4mic_${v}_espuma_E1.png" "$W" "$S" | grep -E "^OK|rror"
done
