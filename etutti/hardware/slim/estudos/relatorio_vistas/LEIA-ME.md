# Vistas com o case transparente (relatório para aprovação, 8 dez 2026)

Feitas pelo Chat a partir de `case/montagem/conjunto.glb` (estado da C7), com trimesh + PyVista fora da tela.

- `v_frente.png`, `v_interface.png`, `v_planta.png`: casca de cima transparente (vistas de cima).
- `b_iso_frente.png`, `b_iso_tras.png`, `b_interface.png`, `b_planta.png`: bandeja (case de baixo) translúcida, vistas por baixo; a planta por baixo é espelhada em relação à de cima.

Para refazer: extrair as malhas do GLB para `/tmp/scene.pkl` (cada nó com bounds e cor; `mesh265` = casca, `mesh0` = bandeja, `mesh272` = pés) e rodar `vistas_cima.py` / `vistas_baixo.py`. Ainda com a placa principal de 1,2 mm: refazer depois da C8.
