# TIQUETE BRÚJULA v4.0: `TATTO-04B` — Diseño Forearm 1:1 de Espacio de Estados MIMO (Diagrama Izquierdo + Ecuaciones Derechas + Overlay)

- **Proyecto:** `04_diagrama_espacio_de_estados`
- **Patrón de Referencia:** `01_circuito_transformador_regulador_lineal/figures/tikz/{master_integrated_v2_clean,master_integrated_math_clean,master_integrated_overlay}.tex`
- **Entregables (MediaBox 1:1 idéntico, formato alargado esbelto para antebrazo):**
  1. `figures/tikz/statespace_forearm_clean.{tex,pdf}` + `figures/renders/statespace_forearm_clean.png` — Diagrama Universal de Espacio de Estados MIMO (`N, K, B, A, C, D, \int dt`, observador de Luenberger con cancelación exacta de `D u` y ganancia `L`) alargado y esbelto (~4.0:1–4.6:1 en la franja gráfica), tinta negra pura, 0 rellenos grises, 0 marcos de dominio, 0 leyendas, 0 prosa en español, solo símbolos matemáticos limpios.
  2. `figures/tikz/statespace_forearm_math_clean.{tex,pdf}` + `figures/renders/statespace_forearm_math_clean.png` — Capa transparente 1:1 únicamente con las ecuaciones exactas de Espacio de Estados escalonadas en orden 1:1 (`rotate=-45`, negrita `\boldmath`, 0 cajas, 0 prosa, incluyendo prefiltro exacto con `-DK`).
  3. `figures/tikz/statespace_forearm_overlay.{tex,pdf}` + `figures/renders/statespace_forearm_overlay.png` — Prueba de registro 1:1 exacto (`0 px` colisiones).