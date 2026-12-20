# GOAL.md — Proyecto 04: Diagrama Universal de Espacio de Estados (MIMO/SISO)

> **Estado:** Dossier completo compilado (`main.pdf`), simulaciones cruzadas Python + MATLAB R2026b en `PASS`, listo para re-auditoría independiente y gate HITL. (Sin `git commit` ni `git push` hasta aprobación humana.)

## 1. Meta Principal
Arquitectura vectorial universal del diagrama de espacio de estados (matrices $\mathbf{A}, \mathbf{B}, \mathbf{C}, \mathbf{D}$ con $\mathbf{D}\neq\mathbf{0}$ general), lazos de realimentación de estados estimados, observador de Luenberger con cancelación exacta de transmisión directa, controlabilidad/observabilidad (Kalman, PBH, Gramianos de horizonte finito e infinito vía Lyapunov), principio de separación y validación computacional cruzada.

La entrega final es un dossier técnico autocontenido en LuaLaTeX (`main.pdf`) con figura maestra vectorial `standalone` en `figures/tikz/` y modelos reproducibles en `simulations/` embebidos bajo ISO 32000-1 (`embedfile`).

## 2. Criterios de Éxito (Estándar Tatto)
- **Métrica 1 (Base de Conocimiento):** `KnowledgeBase/` poblado con 18 fuentes primarias verificadas (`CATALOG_PRIMARY_SOURCES.md`) y nota técnica (`01_state_space_mimo_theory.md`).
- **Métrica 2 (Precisión Visual):** Figuras en `figures/tikz/` compiladas sin errores, 100% monocromáticas, 100% ortogonales Manhattan, sin colisiones y con 4 capas PGF aisladas (`chassis`, `background`, `main`, `foreground`).
- **Métrica 3 (Agnosticismo Paramétrico):** Formulación simbólica general sin magnitudes arbitrarias quemadas en la teoría ni en el diagrama maestro; valores concretos confinados a `simulations/`.
- **Métrica 4 (Validación Computacional):** Motores ejecutables en `simulations/python/` (NumPy/SciPy, `DOP853`) y `simulations/matlab/` (MATLAB R2026b núcleo `ode45`, sin toolboxes opcionales) consistentes 1:1 con el texto y tablas del dossier (`max_abs_diff < 1e-6`).
- **Métrica 5 (Compilación Modular):** `main.tex` compila limpiamente en LuaLaTeX con 0 errores, 0 referencias indefinidas, 0 *overfull* y 4 artefactos embebidos ISO 32000-1.

## 3. Restricciones Específicas
- Escritura estrictamente confinada a `04_diagrama_espacio_de_estados/`.
- Prohibido `git commit` o `git push` sin aprobación HITL final.
- Todas las reglas globales de [../GOAL.md](../GOAL.md) y [../AGENTS.md](../AGENTS.md) aplican de forma vinculante.
