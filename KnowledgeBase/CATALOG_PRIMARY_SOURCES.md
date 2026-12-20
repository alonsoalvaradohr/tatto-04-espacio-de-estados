# Catálogo de Fuentes Primarias Verificadas — TATTO-04

**Proyecto:** `04_diagrama_espacio_de_estados` (Diagrama Universal de Espacio de Estados MIMO/SISO)  
**Dominio:** Ingeniería de Control Moderna y Sistemas Lineales Multivariables  
**Estándar:** 2026 Agnostic Standard / Tatto KnowledgeBase  
**Verificación Bibliográfica:** Metadatos verificados mediante búsqueda web primaria y catálogos editoriales / IEEE / SIAM / Indagationes Mathematicae / CTAN.

---

## 1. Monografías y Libros de Referencia (Nivel Posgrado e Industrial)

| Clave | Autor(es) | Título | Edición / Editorial | Año | ISBN Verificado | Uso Principal en TATTO-04 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `chen2013` | Chi-Tsong Chen | *Linear System Theory and Design* | 4th ed., Oxford University Press | 2013 | `978-0199959570` (int. `978-0199964543`) | Formulación LTI MIMO, matriz de transición, Cayley-Hamilton, realizaciones mínimas, Gramianos, controlabilidad y observabilidad, separación. |
| `ogata2010` | Katsuhiko Ogata | *Modern Control Engineering* | 5th ed., Pearson / Prentice Hall | 2010 | `978-0136156734` | Diseño de reguladores por asignación de polos, fórmula de Ackermann, observadores de orden completo y reducido, arquitectura de diagramas de bloques. |
| `kailath1980` | Thomas Kailath | *Linear Systems* | Prentice Hall | 1980 | `978-0135369616` | Teoría estructural multivariable, matriz de sistema de Rosenbrock, ceros invariantes/transmisión, equivalencia polinomial y realizaciones canónicas. |
| `friedland1986` | Bernard Friedland | *Control System Design: An Introduction to State-Space Methods* | McGraw-Hill (reimp. Dover, 2005) | 1986 | `978-0070224414` (Dover `978-0486442785`) | Síntesis estado-espacio orientada a diseño industrial, observadores deterministas, seguimiento de referencia y principio de separación. |
| `astrom2021` | Karl Johan Åström y Richard M. Murray | *Feedback Systems: An Introduction for Scientists and Engineers* | 2nd ed., Princeton University Press | 2021 | `978-0691193984` (eBook `978-0691213477`) | Notación moderna de realimentación de estados, ganancia de prealimentación $k_r / \mathbf{N}$, estabilidad de Lyapunov y estimadores (`fbsbook.org`). |
| `franklin2019` | Gene F. Franklin, J. David Powell y Abbas Emami-Naeini | *Feedback Control of Dynamic Systems* | 8th ed., Pearson | 2019 | `978-0134685717` (Global `978-1292274522`) | Formulación matricial $\begin{bmatrix}\mathbf{A}&\mathbf{B}\\\mathbf{C}&\mathbf{D}\end{bmatrix}\begin{bmatrix}\mathbf{N}_x\\\mathbf{N}_u\end{bmatrix}=\begin{bmatrix}\mathbf{0}\\\mathbf{I}\end{bmatrix}$ para seguimiento de escalón con $\mathbf{D}\neq\mathbf{0}$. |
| `antsaklis2006` | Panos J. Antsaklis y Anthony N. Michel | *Linear Systems* | Corrected printing, Birkhäuser Boston | 2006 | `978-0817644345` | Teoría rigurosa de la matriz de transición, descomposición de Kalman, estabilidad interna y equivalencia de realizaciones. |

---

## 2. Artículos Fundacionales Primarios (Peer-Reviewed)

| Clave | Autor(es) | Título | Publicación | Año | Vol. / Págs. | Contribución Verificada |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `kalman1960` | R. E. Kalman | *"On the General Theory of Control Systems"* | *Proc. First IFAC Congress on Automatic Control* (Moscow), Butterworths, London | 1960 | pp. 481–493 | Introducción axiomática del espacio de estados, definiciones de controlabilidad y observabilidad, y principio de dualidad. |
| `kalman1963` | R. E. Kalman | *"Mathematical Description of Linear Dynamical Systems"* | *J. Soc. Ind. Appl. Math. Ser. A: Control* (*SIAM J. Control*) | 1963 | Vol. 1, No. 2, pp. 152–192 | Descomposición canónica de Kalman en cuatro subespacios y teoría de realizaciones mínimas. |
| `luenberger1964` | D. G. Luenberger | *"Observing the State of a Linear System"* | *IEEE Transactions on Military Electronics* | 1964 | Vol. 8, No. 2, pp. 74–80 | Primera construcción formal del observador determinista de estado para sistemas lineales. |
| `luenberger1966` | D. G. Luenberger | *"Observers for Multivariable Systems"* | *IEEE Transactions on Automatic Control* | 1966 | Vol. AC-11, No. 2, pp. 190–197 | Extensión del observador determinista y reducción de orden al caso MIMO general. |
| `luenberger1971` | D. G. Luenberger | *"An Introduction to Observers"* | *IEEE Transactions on Automatic Control* | 1971 | Vol. 16, No. 6, pp. 596–602 | Síntesis unificada de observadores identidad, de orden reducido, principio de separación y asignación de polos del error. |
| `wonham1967` | W. M. Wonham | *"On Pole Assignment in Multi-Input Controllable Linear Systems"* | *IEEE Transactions on Automatic Control* | 1967 | Vol. AC-12, No. 6, pp. 660–665 | Teorema fundamental de asignación arbitraria de polos por realimentación de estados en sistemas MIMO controlables. |
| `hautus1969` | M. L. J. Hautus | *"Controllability and Observability Conditions of Linear Autonomous Systems"* | *Indagationes Mathematicae* (*Proc. Kon. Ned. Akad. Wetensch. Ser. A*) | 1969 | Vol. 72, Issue 5, pp. 443–448 | Criterio modal de rango (test PBH / lema de Hautus) para controlabilidad, observabilidad, estabilizabilidad y detectabilidad. |
| `ackermann1972` | J. Ackermann | *"Der Entwurf linearer Regelungssysteme im Zustandsraum"* | *Regelungstechnik* | 1972 | Vol. 20, No. 7, pp. 297–300 | Fórmula algebraica cerrada para asignación de polos en sistemas SISO controlables (y forma dual observable). |
| `kautsky1985` | J. Kautsky, N. K. Nichols y P. Van Dooren | *"Robust Pole Assignment in Linear State Feedback"* | *International Journal of Control* | 1985 | Vol. 41, Issue 5, pp. 1129–1155 | Algoritmo numéricamente robusto de asignación de polos MIMO (base de `place` en MATLAB y `scipy.signal.place_poles`). |

---

## 3. Estándares de Síntesis Vectorial y Documentación (CTAN / ISO)

| Clave | Referencia | Versión / Estándar | Aplicación en TATTO-04 |
| :--- | :--- | :--- | :--- |
| `pgf2023` | Till Tantau y colaboradores, *The TikZ and PGF Packages Manual* (CTAN `pgf`) | v3.1.10+ (`layers`, `backgrounds`, `arrows.meta`, `positioning`, `calc`, `fit`) | Separación explícita de capas PGF (`chassis,background,main,foreground`), enrutamiento ortogonal Manhattan (`|-` / `-|`) y flechas `Latex`/`Stealth`. |
| `iso32000` | *PDF 1.7 / 2.0 Specification* (paquete CTAN `embedfile`) | ISO 32000-1 | Incrustación física verificable de los scripts Python/MATLAB y archivos JSON de métricas en `main.pdf`. |
| `tatto01` | Proyecto `01_circuito_transformador_regulador_lineal` (referencia interna solo lectura) | 2026 Multi-Agent Standard | Plantilla arquitectónica de modularidad LuaLaTeX (`main.tex`, `preamble/`, `wrapper+body`, `appendices/A_digital_twins.tex`). |

---

## 4. Decisiones de Arquitectura Derivadas de la Literatura

1. **Notación agnóstica estándar IEEE/Chen:** Vectores columna en negrita minúscula ($\mathbf{x} \in \mathbb{R}^n$, $\mathbf{u} \in \mathbb{R}^m$, $\mathbf{y} \in \mathbb{R}^p$, $\mathbf{r} \in \mathbb{R}^p$) y matrices en negrita mayúscula ($\mathbf{A}, \mathbf{B}, \mathbf{C}, \mathbf{D}, \mathbf{K}, \mathbf{L}, \mathbf{N}$).
2. **Transmisión directa general $\mathbf{D} \neq \mathbf{0}$:** El diagrama maestro y todas las demostraciones contemplan explícitamente $\mathbf{D} \neq \mathbf{0}$. En particular:
   - En el observador de Luenberger, la predicción es $\hat{\mathbf{y}} = \mathbf{C}\hat{\mathbf{x}} + \mathbf{D}\mathbf{u}$, de modo que el término $\mathbf{D}\mathbf{u}$ se cancela exactamente en la innovación $\mathbf{e}_y = \mathbf{y} - \hat{\mathbf{y}} = \mathbf{C}\tilde{\mathbf{x}}$.
   - En el cálculo exacto del prefiltro de seguimiento $\mathbf{N}$ (para $\mathbf{r}$ escalón constante y $m=p$), se emplea la fórmula exacta derivada de la matriz de Rosenbrock en $s=0$ (ver `01_state_space_mimo_theory.md` §5):
     $$\mathbf{N} = \left[\mathbf{D} - (\mathbf{C} - \mathbf{D}\mathbf{K})(\mathbf{A} - \mathbf{B}\mathbf{K})^{-1}\mathbf{B}\right]^{-1},$$
     evitando el error habitual de omitir $-\mathbf{D}\mathbf{K}$ cuando $\mathbf{D} \neq \mathbf{0}$.
3. **Resolución visual monocromática de publicación:** El diagrama maestro `figures/tikz/master_state_space_mimo.tex` se construye 100% en escala de grises/negro sobre fondo blanco, con ruteo ortogonal Manhattan estricto y cajas discontinuas en capa `background` para delimitar los dominios *Planta Física*, *Observador de Luenberger* y *Ley de Control*, más paneles informativos de dimensiones y ecuaciones canónicas.
4. **Doble verificación numérica independiente:** Los scripts Python (`NumPy/SciPy`) y MATLAB (`R2026b` núcleo sin dependencia obligatoria de toolboxes) comparten exactamente las mismas matrices $(\mathbf{A},\mathbf{B},\mathbf{C},\mathbf{D},\mathbf{K},\mathbf{L},\mathbf{N})$ vía `results_metrics.json`, y el criterio de validación cruzada exige concordancia temporal $\|\mathbf{y}_{\mathrm{py}}(t) - \mathbf{y}_{\mathrm{ml}}(t)\|_\infty < 10^{-6}$.
