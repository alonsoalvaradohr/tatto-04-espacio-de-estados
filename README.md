# Proyecto 04: Diagrama Universal de Espacio de Estados (MIMO/SISO)

**Dominio:** Ingeniería de Control Moderna  
**Estado:** IMPLEMENTADO — LISTO PARA RE-AUDITORÍA Y APROBACIÓN HITL  
**Gobernanza Raíz:** [../README.md](../README.md) | [../GOAL.md](../GOAL.md) | [../AGENTS.md](../AGENTS.md) | [../PLAN.md](../PLAN.md)

---

## 1. Alcance Consolidado

Dossier técnico autocontenido en LuaLaTeX (`main.pdf`) que formaliza la arquitectura universal de espacio de estados (matrices $\mathbf{A}, \mathbf{B}, \mathbf{C}, \mathbf{D}$ con caso general $\mathbf{D}\neq\mathbf{0}$), realimentación de estados estimados con prefiltro exacto $\mathbf{N}$, observador de Luenberger con cancelación exacta de $\mathbf{D}\mathbf{u}$, criterios estructurales (Kalman, PBH, Gramianos de horizonte finito e infinito vía Lyapunov y dualidad), principio de separación y validación cruzada Python + MATLAB R2026b.

## 2. Estándares Implementados

- **Motor documental:** LuaLaTeX modular (`main.tex` $\to$ `main.pdf`) con patrón *wrapper + body* y embebido ISO 32000-1 (`embedfile`).
- **Síntesis gráfica:** TikZ monocromático 100% ortogonal Manhattan con 4 capas PGF (`chassis`, `background`, `main`, `foreground`) compilable en modo `standalone`.
- **Validación computacional:** Scripts independientes en Python (`NumPy`/`SciPy`, `DOP853`) y MATLAB R2026b núcleo (`ode45`, `expm`, `eig`, `rank`, `kron`, sin toolboxes opcionales) verificados 1:1 contra las tablas del dossier.
- **Rigor paramétrico:** Formulación 100% simbólica/agnóstica en teoría y figura maestra; valores concretos confinados exclusivamente a `simulations/`.

## 3. Estructura del Proyecto

```text
04_diagrama_espacio_de_estados/
├── README.md          # Esta ficha del proyecto
├── GOAL.md            # Meta, criterios verificables y restricciones
├── PLAN.md            # Plan táctico de capítulos y Phase Gates
├── KnowledgeBase/     # 18 fuentes primarias verificadas y nota técnica
├── preamble/          # Preámbulos modulares LaTeX/TikZ/macros
├── chapters/          # Capítulos 1..4 (wrapper + body)
├── appendices/        # Apéndice A: gemelos digitales embebidos ISO 32000-1
├── figures/           # Diagrama maestro TikZ (figures/tikz/) y gráfica de validación
├── simulations/       # Motores ejecutables y métricas JSON (python, matlab)
└── attachments/       # Directorio reservado para consolidados adicionales
```
