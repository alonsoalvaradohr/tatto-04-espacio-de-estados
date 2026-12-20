# Nota Técnica de Síntesis: Teoría Universal de Espacio de Estados MIMO/SISO

**Documento:** `KB-TATTO-04-001`  
**Ámbito:** Fundamento matemático y arquitectónico de `TATTO-04`  
**Fuentes Base:** `chen2013`, `ogata2010`, `kailath1980`, `friedland1986`, `astrom2021`, `franklin2019`, `kalman1960`, `kalman1963`, `luenberger1964`, `luenberger1966`, `luenberger1971`, `wonham1967`, `hautus1969`, `ackermann1972`, `kautsky1985`.

---

## 1. Modelo Canónico LTI (Continuo y Discreto)

Para un sistema lineal invariante en el tiempo (LTI) de dimensión finita con $n$ estados, $m$ entradas y $p$ salidas:

$$\dot{\mathbf{x}}(t) = \mathbf{A}\mathbf{x}(t) + \mathbf{B}\mathbf{u}(t), \qquad \mathbf{y}(t) = \mathbf{C}\mathbf{x}(t) + \mathbf{D}\mathbf{u}(t),$$

donde $\mathbf{x}(t) \in \mathbb{R}^n$, $\mathbf{u}(t) \in \mathbb{R}^m$, $\mathbf{y}(t) \in \mathbb{R}^p$, y las matrices reales constantes satisfacen:
$$\mathbf{A} \in \mathbb{R}^{n\times n}, \quad \mathbf{B} \in \mathbb{R}^{n\times m}, \quad \mathbf{C} \in \mathbb{R}^{p\times n}, \quad \mathbf{D} \in \mathbb{R}^{p\times m}.$$

Bajo retenedor de orden cero (ZOH) con periodo de muestreo $T_s > 0$, la discretización exacta es:

$$\mathbf{x}[k+1] = \boldsymbol{\Phi}\mathbf{x}[k] + \boldsymbol{\Gamma}\mathbf{u}[k], \qquad \mathbf{y}[k] = \mathbf{C}\mathbf{x}[k] + \mathbf{D}\mathbf{u}[k],$$
$$\boldsymbol{\Phi} = e^{\mathbf{A}T_s}, \qquad \boldsymbol{\Gamma} = \left(\int_0^{T_s} e^{\mathbf{A}\tau}\,d\tau\right)\mathbf{B}.$$

Nota: si $\mathbf{A}$ es no singular, $\boldsymbol{\Gamma} = \mathbf{A}^{-1}(e^{\mathbf{A}T_s} - \mathbf{I}_n)\mathbf{B}$; la forma integral permanece válida incluso cuando $\mathbf{A}$ es singular (mediante la matriz exponencial por bloques de Van Loan).

---

## 2. Matriz de Transición y Respuesta en el Dominio de Laplace

La matriz de transición $\mathbf{\Psi}(t) = e^{\mathbf{A}t} = \sum_{k=0}^{\infty} \frac{\mathbf{A}^k t^k}{k!}$ satisface $\dot{\mathbf{\Psi}}(t) = \mathbf{A}\mathbf{\Psi}(t)$, $\mathbf{\Psi}(0)=\mathbf{I}_n$, propiedad de grupo $\mathbf{\Psi}(t_2 - t_0) = \mathbf{\Psi}(t_2 - t_1)\mathbf{\Psi}(t_1 - t_0)$ e invertibilidad $\mathbf{\Psi}(-t) = \mathbf{\Psi}(t)^{-1}$.

La solución temporal única para entrada $\mathbf{u}(\cdot)$ continua a trozos y estado inicial $\mathbf{x}(t_0)$ es:

$$\mathbf{x}(t) = e^{\mathbf{A}(t-t_0)}\mathbf{x}(t_0) + \int_{t_0}^{t} e^{\mathbf{A}(t-\tau)}\mathbf{B}\mathbf{u}(\tau)\,d\tau.$$

Aplicando la transformada unilateral de Laplace ($\mathbf{x}(0^-)=\mathbf{0}$):

$$\mathbf{G}(s) = \mathbf{C}(s\mathbf{I}_n - \mathbf{A})^{-1}\mathbf{B} + \mathbf{D} \in \mathbb{C}^{p\times m},$$

con polinomio característico $\Delta(s) = \det(s\mathbf{I}_n - \mathbf{A})$. Bajo cualquier transformación de similitud $\mathbf{z}(t) = \mathbf{T}\mathbf{x}(t)$ ($\det\mathbf{T}\neq 0$), las matrices $(\mathbf{T}\mathbf{A}\mathbf{T}^{-1}, \mathbf{T}\mathbf{B}, \mathbf{C}\mathbf{T}^{-1}, \mathbf{D})$ preservan $\Delta(s)$ y $\mathbf{G}(s)$.

---

## 3. Controlabilidad, Observabilidad, PBH y Gramianos

- **Matriz de controlabilidad de Kalman:** $\mathcal{C} = \begin{bmatrix}\mathbf{B} & \mathbf{A}\mathbf{B} & \cdots & \mathbf{A}^{n-1}\mathbf{B}\end{bmatrix} \in \mathbb{R}^{n\times nm}$. El par $(\mathbf{A},\mathbf{B})$ es completamente controlable $\iff \operatorname{rank}(\mathcal{C}) = n$.
- **Matriz de observabilidad de Kalman:** $\mathcal{O} = \begin{bmatrix}\mathbf{C}^\top & (\mathbf{C}\mathbf{A})^\top & \cdots & (\mathbf{C}\mathbf{A}^{n-1})^\top\end{bmatrix}^\top \in \mathbb{R}^{np\times n}$. El par $(\mathbf{A},\mathbf{C})$ es completamente observable $\iff \operatorname{rank}(\mathcal{O}) = n$.
- **Criterio modal PBH (Hautus, 1969):**
  - $(\mathbf{A},\mathbf{B})$ controlable $\iff \operatorname{rank}[\lambda\mathbf{I}_n - \mathbf{A}\;\;\mathbf{B}] = n,\;\forall\lambda\in\sigma(\mathbf{A})$.
  - $(\mathbf{A},\mathbf{C})$ observable $\iff \operatorname{rank}\begin{bmatrix}\lambda\mathbf{I}_n - \mathbf{A}\\\mathbf{C}\end{bmatrix} = n,\;\forall\lambda\in\sigma(\mathbf{A})$.
  - **Estabilizabilidad:** la condición de controlabilidad se cumple para todo $\lambda\in\sigma(\mathbf{A})$ con $\operatorname{Re}(\lambda)\ge 0$.
  - **Detectabilidad:** la condición de observabilidad se cumple para todo $\lambda\in\sigma(\mathbf{A})$ con $\operatorname{Re}(\lambda)\ge 0$.
- **Gramianos de horizonte finito ($t_1 > 0$):**
  $$\mathbf{W}_c(t_1) = \int_0^{t_1} e^{\mathbf{A}\tau}\mathbf{B}\mathbf{B}^\top e^{\mathbf{A}^\top\tau}\,d\tau, \qquad \mathbf{W}_o(t_1) = \int_0^{t_1} e^{\mathbf{A}^\top\tau}\mathbf{C}^\top\mathbf{C} e^{\mathbf{A}\tau}\,d\tau.$$
  $(\mathbf{A},\mathbf{B})$ es controlable $\iff \mathbf{W}_c(t_1) \succ 0$; $(\mathbf{A},\mathbf{C})$ es observable $\iff \mathbf{W}_o(t_1) \succ 0$.
- **Gramianos de horizonte infinito ($\mathbf{A}$ Hurwitz):** resuelven las ecuaciones continuas de Lyapunov:
  $$\mathbf{A}\mathbf{W}_c + \mathbf{W}_c\mathbf{A}^\top + \mathbf{B}\mathbf{B}^\top = \mathbf{0}, \qquad \mathbf{A}^\top\mathbf{W}_o + \mathbf{W}_o\mathbf{A} + \mathbf{C}^\top\mathbf{C} = \mathbf{0}.$$
  Si $\mathbf{A}$ posee autovalores con $\operatorname{Re}(\lambda) \ge 0$, las integrales impropias no convergen y la solución de Lyapunov ya no define un Gramiano válido.

---

## 4. Observador de Luenberger con Transmisión Directa ($\mathbf{D}\neq\mathbf{0}$)

$$\hat{\mathbf{y}}(t) = \mathbf{C}\hat{\mathbf{x}}(t) + \mathbf{D}\mathbf{u}(t), \qquad \mathbf{e}_y(t) = \mathbf{y}(t) - \hat{\mathbf{y}}(t) = \mathbf{C}\tilde{\mathbf{x}}(t),$$
$$\dot{\hat{\mathbf{x}}}(t) = \mathbf{A}\hat{\mathbf{x}}(t) + \mathbf{B}\mathbf{u}(t) + \mathbf{L}\mathbf{e}_y(t) = (\mathbf{A}-\mathbf{L}\mathbf{C})\hat{\mathbf{x}}(t) + (\mathbf{B}-\mathbf{L}\mathbf{D})\mathbf{u}(t) + \mathbf{L}\mathbf{y}(t).$$

Con $\tilde{\mathbf{x}} = \mathbf{x} - \hat{\mathbf{x}}$, el término $\mathbf{D}\mathbf{u}(t)$ se cancela de manera exacta y la dinámica del error es autónoma: $\dot{\tilde{\mathbf{x}}}(t) = (\mathbf{A} - \mathbf{L}\mathbf{C})\tilde{\mathbf{x}}(t)$.

---

## 5. Prefiltro de Referencia $\mathbf{N}$ Exacto para $\mathbf{D}\neq\mathbf{0}$

Con $\mathbf{u}(t) = \mathbf{N}\mathbf{r}(t) - \mathbf{K}\hat{\mathbf{x}}(t)$ y $\mathbf{A}-\mathbf{B}\mathbf{K}$ Hurwitz, en régimen permanente ($\tilde{\mathbf{x}}\to\mathbf{0}$, $\dot{\mathbf{x}}=\mathbf{0}$):

$$\mathbf{x}_{ss} = -(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B}\mathbf{N}\mathbf{r},$$
$$\mathbf{y}_{ss} = \left[\mathbf{D} - (\mathbf{C}-\mathbf{D}\mathbf{K})(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B}\right]\mathbf{N}\mathbf{r}.$$

Por consiguiente, para $m=p$, existe un único prefiltro $\mathbf{N}$ que garantiza $\mathbf{y}_{ss}=\mathbf{r}$ si y solo si la matriz de sistema de Rosenbrock en $s=0$, $\mathbf{P}(0)=\begin{bmatrix}\mathbf{A}&\mathbf{B}\\\mathbf{C}&\mathbf{D}\end{bmatrix}$, es no singular (ausencia de ceros de transmisión en $s=0$), viniendo dado por:

$$\mathbf{N} = \left[\mathbf{D} - (\mathbf{C}-\mathbf{D}\mathbf{K})(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B}\right]^{-1} = \mathbf{N}_u + \mathbf{K}\mathbf{N}_x,$$

donde $\begin{bmatrix}\mathbf{A}&\mathbf{B}\\\mathbf{C}&\mathbf{D}\end{bmatrix}\begin{bmatrix}\mathbf{N}_x\\\mathbf{N}_u\end{bmatrix} = \begin{bmatrix}\mathbf{0}\\\mathbf{I}_p\end{bmatrix}$. Cuando $\mathbf{D}=\mathbf{0}$, esta expresión se reduce a la fórmula clásica $\mathbf{N} = -\left[\mathbf{C}(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B}\right]^{-1}$.

> **Advertencia crítica de ingeniería:** Omitir el término $-\mathbf{D}\mathbf{K}$ cuando $\mathbf{D}\neq\mathbf{0}$ (es decir, usar erróneamente $-[\mathbf{C}(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B}-\mathbf{D}]^{-1}$) induce un error estacionario sistemático no nulo siempre que $\mathbf{D}\mathbf{K}(\mathbf{A}-\mathbf{B}\mathbf{K})^{-1}\mathbf{B} \neq \mathbf{0}$. Este efecto se cuantifica explícitamente en la validación computacional (`Planta 2` y `Planta 3`).

---

## 6. Principio de Separación

En coordenadas $[\mathbf{x}^\top\;\;\tilde{\mathbf{x}}^\top]^\top$:

$$\begin{bmatrix}\dot{\mathbf{x}}\\\dot{\tilde{\mathbf{x}}}\end{bmatrix} = \begin{bmatrix}\mathbf{A}-\mathbf{B}\mathbf{K} & \mathbf{B}\mathbf{K}\\\mathbf{0} & \mathbf{A}-\mathbf{L}\mathbf{C}\end{bmatrix}\begin{bmatrix}\mathbf{x}\\\tilde{\mathbf{x}}\end{bmatrix} + \begin{bmatrix}\mathbf{B}\mathbf{N}\\\mathbf{0}\end{bmatrix}\mathbf{r}(t), \qquad \mathbf{y}(t) = \begin{bmatrix}\mathbf{C}-\mathbf{D}\mathbf{K} & \mathbf{D}\mathbf{K}\end{bmatrix}\begin{bmatrix}\mathbf{x}\\\tilde{\mathbf{x}}\end{bmatrix} + \mathbf{D}\mathbf{N}\mathbf{r}(t).$$

Por estructura triangular superior por bloques, $\sigma(\mathbf{A}_{\mathrm{aug}}) = \sigma(\mathbf{A}-\mathbf{B}\mathbf{K}) \cup \sigma(\mathbf{A}-\mathbf{L}\mathbf{C})$, y los modos del observador son inalcanzables desde $\mathbf{r}(t)$. Por tanto, la función de transferencia entrada-salida $\mathbf{T}_{ry}(s)$ coincide idénticamente con la de realimentación de estado completo.
