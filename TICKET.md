# TIQUETE BRÚJULA v4.0: `TATTO-04` — Diagrama de Espacio de Estados para Sistemas de Control Complejos (MIMO)

| Campo | Valor |
| :--- | :--- |
| **ID de Tiquete** | `TATTO-04` |
| **Proyecto** | `04_diagrama_espacio_de_estados` |
| **Dominio** | Ingeniería de Control |
| **Repositorio Local** | `E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\04_diagrama_espacio_de_estados` |
| **Repositorio GitHub** | `https://github.com/alonsoalvaradohr/tatto-04-espacio-de-estados` |
| **Referencia Canónica** | `E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\01_circuito_transformador_regulador_lineal` (`main.pdf`, `main.tex`, `preamble/`, `chapters/06_integrated_system_body.tex`, `appendices/A_digital_twins.tex`) |
| **Hard-Harness** | BRÚJULA v4.0 (`S0..S8`, auditoría adversarial `S5` obligatoria, gate HITL `S7`) |

---

## 1. Objetivo y Filosofía (Análogo al Proyecto 01)
Crear un dossier científico-técnico completo, autocontenido, paramétricamente agnóstico y reproducible en **LuaLaTeX** (`main.pdf`), respaldado por fuentes primarias (`KnowledgeBase/`), una figura maestra vectorial determinista (`figures/tikz/`) y scripts ejecutables de verificación simbólica/numérica (`simulations/`) embebidos dentro del propio PDF mediante **ISO 32000-1 (`embedfile`)**.

---

## 2. Cuerpo Analítico y Ecuaciones Objetivo (100% Agnósticas)
- Ecuación de estado y salida (LTI MIMO continuo): $\dot{\mathbf{x}}(t) = \mathbf{A}\mathbf{x}(t) + \mathbf{B}\mathbf{u}(t)$, $\mathbf{y}(t) = \mathbf{C}\mathbf{x}(t) + \mathbf{D}\mathbf{u}(t)$.
- Solución temporal y matriz de transición: $\mathbf{x}(t) = e^{\mathbf{A}(t-t_0)}\mathbf{x}(t_0) + \int_{t_0}^{t} e^{\mathbf{A}(t-\tau)}\mathbf{B}\mathbf{u}(\tau)\,d\tau$.
- Matriz de transferencia: $\mathbf{G}(s) = \mathbf{C}(s\mathbf{I} - \mathbf{A})^{-1}\mathbf{B} + \mathbf{D}$, polinomio característico $\det(s\mathbf{I}-\mathbf{A}) = 0$.
- Controlabilidad y observabilidad (Kalman): $\mathcal{C} = [\mathbf{B}\;\mathbf{A}\mathbf{B}\;\cdots\;\mathbf{A}^{n-1}\mathbf{B}]$, $\mathcal{O} = [\mathbf{C}^\top\;(\mathbf{C}\mathbf{A})^\top\;\cdots\;(\mathbf{C}\mathbf{A}^{n-1})^\top]^\top$.
- Realimentación de estados $\mathbf{u} = -\mathbf{K}\mathbf{x} + \mathbf{N}\mathbf{r}$, observador de Luenberger $\dot{\hat{\mathbf{x}}} = (\mathbf{A}-\mathbf{L}\mathbf{C})\hat{\mathbf{x}} + \mathbf{B}\mathbf{u} + \mathbf{L}\mathbf{y}$ y principio de separación.

---

## 3. Especificación de la Figura / Diagrama Maestro Agnóstico
Diagrama maestro vectorial en TikZ (`standalone`, monocromático, ruteo 100% ortogonal Manhattan, cero colisiones, capas PGF `background`/`main`/`foreground`) representando la arquitectura completa y agnóstica de Espacio de Estados MIMO: señal $\mathbf{u}(t)$, bloques matriciales $\mathbf{B}, \mathbf{A}, \mathbf{C}, \mathbf{D}$, banco integrador vectorial $\int dt \equiv \frac{1}{s}\mathbf{I}$, bus vectorial de estados $\mathbf{x}(t)$ (con notación de vector/dimensión $n, m, p$), realimentación de estados $-\mathbf{K}$ y observador de Luenberger acoplado $\mathbf{L}$ en capa estructural clara, más panel simbólico de matrices y leyes fundamentales.

---

## 4. Gemelos Digitales y Pruebas de Agnosticismo Paramétrico
Scripts reproducibles en `simulations/python/` (Python + SymPy/SciPy/Control) y `simulations/matlab/` (MATLAB `.m` + generación opcional de modelo Simulink) que demuestren el agnosticismo inyectando al menos 3 plantas físicas distintas (p. ej. péndulo invertido, circuito RLC acoplado y sistema masa-resorte-amortiguador multivariable) bajo el mismo motor genérico $(\mathbf{A},\mathbf{B},\mathbf{C},\mathbf{D},\mathbf{K},\mathbf{L})$, validando asignación de polos, principio de separación y convergencia del error de estimación.

---

## 5. Fuentes Primarias Iniciales Recomendadas (`KnowledgeBase/`)
- Chen, C.-T. — *Linear System Theory and Design*
- Ogata, K. — *Modern Control Engineering* (espacio de estados, Ackermann y observadores)
- Friedland, B. — *Control System Design: An Introduction to State-Space Methods*

---

## 6. Criterios de Aceptación (Gate `S7` HITL)
1. `KnowledgeBase/` poblado con catálogo de fuentes verificadas y notas técnicas.
2. `figures/tikz/` compila en modo `standalone` bajo LuaLaTeX con 0 colisiones visuales (inspección visual del PDF/PNG renderizado) y capas PGF separadas.
3. Scripts en `simulations/` se ejecutan sin errores y prueban agnosticismo paramétrico bajo múltiples juegos de parámetros; las métricas en tablas de `main.pdf` coinciden 1:1 con salidas reales.
4. `main.tex` compila limpiamente en LuaLaTeX a `main.pdf` con artefactos embebidos (`embedfile`), *overfull/underfull* < 5% y cero archivos temporales residuales.
5. Ciclo BRÚJULA `S0..S7` cumplido (incluyendo auditoría adversarial `S5`), listo para aprobación humana `bf approve TATTO-04` y `S8` commit + push a `https://github.com/alonsoalvaradohr/tatto-04-espacio-de-estados`.

---

## 7. Comando de Registro BRÚJULA v4.0 (`bf start`)
```powershell
E:\alons\Downloads\JardinZen_Digital\bf.cmd start --ticket TATTO-04 --kind BEHAVIORAL_CODE --repo "E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\04_diagrama_espacio_de_estados" --observed "Andamiaje inicial en 04_diagrama_espacio_de_estados; 0 capitulos, 0 figuras standalone, 0 simulaciones ejecutadas y sin main.pdf compilado." --desired "Dossier tecnico autocontenido TATTO-04 (Espacio de Estados) compilado en LuaLaTeX (main.pdf) con KnowledgeBase verificada, demostracion simbolica agnostica, figura maestra vectorial standalone sin colisiones, simulaciones ejecutadas y embebidas ISO 32000-1." --allow "GOAL.md" "PLAN.md" "README.md" "TICKET.md" "main.tex" "KnowledgeBase/" "preamble/" "chapters/" "appendices/" "figures/" "simulations/" "attachments/" --test-cmd "lualatex --interaction=nonstopmode main.tex"
```

---

## 8. Prompt de Arranque para Chat Independiente
```text
Actúa bajo el Hard-Harness **BRÚJULA v4.0** (lee obligatoriamente `C:\Users\alons\.gemini\config\skills\brujula-local-agent\SKILL.md` antes de ejecutar cualquier herramienta de escritura) para ejecutar de principio a fin el tiquete **TATTO-04**: **Diagrama de Espacio de Estados para Sistemas de Control Complejos (MIMO)**.

### Contexto y Repositorio Exclusivo
- **Repositorio local (tu único sandbox de escritura):** `E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\04_diagrama_espacio_de_estados`
- **Repositorio GitHub propio:** `https://github.com/alonsoalvaradohr/tatto-04-espacio-de-estados`
- **Tiquete completo en disco:** `E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\04_diagrama_espacio_de_estados\TICKET.md` (léelo primero junto con `GOAL.md`, `PLAN.md` y `AGENTS.md`).
- **Referencia arquitectónica canónica (SOLO LECTURA):** `E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\01_circuito_transformador_regulador_lineal` (`main.pdf`, `main.tex`, `preamble/`, `chapters/06_integrated_system_body.tex`, `appendices/A_digital_twins.tex`, `figures/tikz/master_integrated_system.tex`). Replicar exactamente esta filosofía, nivel de rigor, modularidad LuaLaTeX, estética monocromática vectorial, validación cruzada y embebido ISO 32000-1.

### Meta del Dossier (TATTO-04)
Construir un dossier técnico-científico autocontenido (`main.tex` -> `main.pdf` en LuaLaTeX) completamente análogo al Proyecto 01:
1. **Base de Conocimiento (`KnowledgeBase/`):** Investigar y catalogar fuentes primarias autoritativas del tema (`CATALOG_PRIMARY_SOURCES.md` + notas técnicas de síntesis).
2. **Formalización Matemática Agnóstica (`chapters/`):** Demostrar rigurosamente, justificar e interpretar:
   - Ecuación de estado y salida (LTI MIMO continuo): $\dot{\mathbf{x}}(t) = \mathbf{A}\mathbf{x}(t) + \mathbf{B}\mathbf{u}(t)$, $\mathbf{y}(t) = \mathbf{C}\mathbf{x}(t) + \mathbf{D}\mathbf{u}(t)$.
   - Solución temporal y matriz de transición: $\mathbf{x}(t) = e^{\mathbf{A}(t-t_0)}\mathbf{x}(t_0) + \int_{t_0}^{t} e^{\mathbf{A}(t-\tau)}\mathbf{B}\mathbf{u}(\tau)\,d\tau$.
   - Matriz de transferencia: $\mathbf{G}(s) = \mathbf{C}(s\mathbf{I} - \mathbf{A})^{-1}\mathbf{B} + \mathbf{D}$, polinomio característico $\det(s\mathbf{I}-\mathbf{A}) = 0$.
   - Controlabilidad y observabilidad (Kalman): $\mathcal{C} = [\mathbf{B}\;\mathbf{A}\mathbf{B}\;\cdots\;\mathbf{A}^{n-1}\mathbf{B}]$, $\mathcal{O} = [\mathbf{C}^\top\;(\mathbf{C}\mathbf{A})^\top\;\cdots\;(\mathbf{C}\mathbf{A}^{n-1})^\top]^\top$.
   - Realimentación de estados $\mathbf{u} = -\mathbf{K}\mathbf{x} + \mathbf{N}\mathbf{r}$, observador de Luenberger $\dot{\hat{\mathbf{x}}} = (\mathbf{A}-\mathbf{L}\mathbf{C})\hat{\mathbf{x}} + \mathbf{B}\mathbf{u} + \mathbf{L}\mathbf{y}$ y principio de separación.
3. **Figura / Diagrama Maestro Agnóstico (`figures/tikz/`):** Diagrama maestro vectorial en TikZ (`standalone`, monocromático, ruteo 100% ortogonal Manhattan, cero colisiones, capas PGF `background`/`main`/`foreground`) representando la arquitectura completa y agnóstica de Espacio de Estados MIMO: señal $\mathbf{u}(t)$, bloques matriciales $\mathbf{B}, \mathbf{A}, \mathbf{C}, \mathbf{D}$, banco integrador vectorial $\int dt \equiv \frac{1}{s}\mathbf{I}$, bus vectorial de estados $\mathbf{x}(t)$ (con notación de vector/dimensión $n, m, p$), realimentación de estados $-\mathbf{K}$ y observador de Luenberger acoplado $\mathbf{L}$ en capa estructural clara, más panel simbólico de matrices y leyes fundamentales.
4. **Gemelos Digitales y Pruebas Paramétricas (`simulations/`):** Scripts reproducibles en `simulations/python/` (Python + SymPy/SciPy/Control) y `simulations/matlab/` (MATLAB `.m` + generación opcional de modelo Simulink) que demuestren el agnosticismo inyectando al menos 3 plantas físicas distintas (p. ej. péndulo invertido, circuito RLC acoplado y sistema masa-resorte-amortiguador multivariable) bajo el mismo motor genérico $(\mathbf{A},\mathbf{B},\mathbf{C},\mathbf{D},\mathbf{K},\mathbf{L})$, validando asignación de polos, principio de separación y convergencia del error de estimación. Todas las tablas/métricas del PDF deben provenir de salidas reales ejecutadas, probando el agnosticismo con múltiples juegos de parámetros.
5. **Empaquetado ISO 32000-1 (`appendices/A_digital_twins.tex`):** Embeber físicamente todos los scripts/netlists en `main.pdf` vía `embedfile` y compilar sin errores ni `overfull` críticos, purgando archivos temporales (`.aux`, `.log`, `.synctex.gz`).

### Protocolo Obligatorio BRÚJULA v4.0 (`S0..S8`)
1. Ejecuta `E:\alons\Downloads\JardinZen_Digital\bf.cmd preflight` y `E:\alons\Downloads\JardinZen_Digital\bf.cmd status` para localizar la corrida ya registrada del tiquete `TATTO-04`.
2. Sigue estrictamente la secuencia `S0 -> S1 -> S2 -> S3 -> S4 -> S5 (auditoría adversarial multi-proveedor) -> S6 (ejecución frugal dentro de E:\OneDrive\08_Boveda_Historica_y_Archivos_Previos\Proyectos_Historicos_y_Disenos\Tatto\04_diagrama_espacio_de_estados) -> S7 (verificación, compilación real de main.pdf, inspección visual de la figura compilada y guía HITL)`.
3. **NO auto-apruebes `S7`** ni ejecutes `bf approve`; al completar `S7` con `main.pdf` compilado, tests verdes y revisión visual sin colisiones, detente en el gate HITL entregando la evidencia verificada y los comandos exactos para que Alonso apruebe `S7` y cierre `S8` (commit + push a `https://github.com/alonsoalvaradohr/tatto-04-espacio-de-estados`).
```

> **PRIORIDAD DE EJECUCIÓN:** `P1` | **BRÚJULA `run_id`:** `RUN-20261218-a9c552a1`

---

## 9. Directriz Reforzada de Iteración Prioritaria (Deep Research + Auditoría Total)
1. **Dominio de Experto Absoluto y Deep Research Inicial (Fase `S3_EXTERNAL_RESEARCH`):**
   - Antes de redactar o codificar, realizar investigación profunda en internet (`search_web`) y literatura primaria de nivel posgrado/industrial, documentando todas las fuentes verificadas en `KnowledgeBase/` (incluyendo `CATALOG_PRIMARY_SOURCES.md`).
2. **Generalización Universal del Diagrama Maestro:**
   - El diagrama/gráfico principal debe representar el **universo completo y agnóstico** del dominio (siguiendo la filosofía de `01_circuito_transformador_regulador_lineal/main.pdf`), con máxima densidad informativa, rigor geométrico/vectorial, separación de capas PGF (`background`/`main`/`foreground`) y cero colisiones.
3. **Auditoría Obligatoria de Tolerancia Cero (CADA Elemento):**
   - Además de la auditoría adversarial multi-proveedor `S5` de BRÚJULA, cada **teorema, lema, corolario, demostración, ecuación, signo, índice, unidad, término, figura compilada y línea de código** (LaTeX, TikZ, Python, MATLAB/Simulink) DEBE ser fiscalizado por un subagente **Auditor** independiente (`invoke_subagent`) antes de darse por válido.
   - Inspección visual obligatoria de todas las figuras compiladas (render PDF -> PNG vía `pdftoppm` + revisión visual con `read_file`).
   - Correspondencia 1:1 verificada entre toda tabla/métrica del PDF y la ejecución real de los scripts en `simulations/`.
4. **Continuidad con Handoff BRÚJULA hasta Completar o Agotar Tokens:**
   - Trabajar de forma continua generando el dossier completo (`main.pdf`), simulaciones, gráficos, demostraciones y pruebas. Si se aproxima agotamiento de cuota/tokens, generar `bf.cmd handoff-pack <TICKET>` y reportar estado verificable para reanudación sin pérdida de contexto.
   - Entorno verificado en este equipo: `lualatex.exe`, `pdftoppm.exe` (TeX Live 2025), `matlab.exe` (R2026b), `C:\Python314\python.exe` (`numpy`, `scipy`, `matplotlib`; usar `scipy`/MATLAB o instalar paquetes si está permitido, verificando ejecución real).
