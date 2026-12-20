# TIQUETE BRÚJULA v4.0: `TATTO-04C` — Ampliación Tipográfica Sin Colisiones en Espacio de Estados Antebrazo (`clean` + `math_clean`)

| Campo | Valor |
| :--- | :--- |
| **ID de Tiquete** | `TATTO-04C` |
| **Proyecto** | `04_diagrama_espacio_de_estados` |
| **Alcance Puntual** | 2 modificaciones: (1) aumentar tamaño de fuente en `figures/tikz/statespace_forearm_math_clean.tex` y (2) aumentar tamaño de fuente/símbolos en `figures/tikz/statespace_forearm_clean.tex`, recompilando `statespace_forearm_overlay.tex` y los 3 PNGs. |

## Criterios de Aceptación
1. **MediaBox 1:1 invariante:** `1516.54 x 892.913 pts` (`Δ = 0.000 pt`) en los 3 PDFs.
2. **Aumento visible de legibilidad para tatuaje en piel** tanto en las 7 ecuaciones `-45°` (`math_clean`) como en bloques, sumadores, signos y señales del diagrama (`clean`).
3. **Cero superposiciones:** `0 px` de colisión entre ecuaciones, `0 px` entre `clean` y `math_clean`, y ningún símbolo/signo tocando líneas, arcos de puente o bordes de bloques (verificado por Auditor Independiente a nivel de píxel y zoom visual).
4. **Higiene:** `0` colores fuera de negro puro (`0 G / 0 g`), `0` archivos temporales residuales.