# Plan de cobertura de la devolución de Pablo

Fuente: «Devolución sobre velo keynesiano» (Google Doc de Pablo): cuatro objeciones, revisión del backtesting,
propuesta en cinco puntos, especificación en nueve pasos y anexo sobre stock de capital.
Estado al **16-dic-2026**, después de los PR #1–#13 (en `main`), #14 (fichas D1a, Q8, Q5; abierto) y #15 («no disponible»; abierto).

> **Documento histórico.** Después de esa fecha se mergearon #14 y #15 y se aprobaron D1a, Q8 y Q5 (17-dic) y ST, O2a, D2 y D4 (23-dic).
> El estado vigente está en `ESTADO.md` y `decisiones/README.md`.

Estados: **Hecho** (en `main`) · **PR #15** (resuelto, falta merge) · **Parcial** · **Pendiente** (se puede hacer ya) ·
**Bloqueado** (espera una decisión o dato de Pablo y Cristian) · **Diferido** (Pablo lo dejó para después).

## 1. Matriz punto por punto

### Las cuatro objeciones al artículo

| # | Punto de Pablo | Estado | Qué falta | Tarea · Linear |
|---|---|---|---|---|
| O1a | Matriz de reproducción 4,8 / 42,6 / 36,6 = totales del Sankey fiscal | **Hecho** (PR #3) | App C rotulada «Fiscal Redistribution», sin c/v/s ni esquemas | IMD-11 |
| O1b | Series c, v, s de 2024 y 2026 iguales a la versión interpolada | **PR #15** | Serie modelada oculta; c, v, s «no disponible» | C10.0 |
| O1c | El artículo no demuestra que los resultados salgan de las operaciones descritas | **Parcial** | Motor común con traza por nodo (C6) y backtest que lo consuma (C8) | C6, C8 · IMD-9 |
| O2a | s = EBE + impuestos + impuesto inflacionario: doble conteo | **PR #15** | Los impuestos ya no se suman a s en ningún módulo; modo fiscal = «flujos fiscales reclasificados» | C10.0 |
| O2b | Inflación: identificar su reflejo en las cuentas y su contrapartida antes de sumarla | **Bloqueado** | Decisión de Hito B (D3) | IMD-15 |
| O2c | EBE bruto con CCF dentro + CCF en c: duplicación | **Diferido** | D4 (cálculo bruto en esta etapa; EBE rotulado «bruto, no es s») | IMD-23 |
| O3 | Tasa de ganancia con flujos en el denominador, no capital adelantado (87 %, 68,6 %) | **PR #15** (retiro) · **Diferido** (cálculo) | p′ «no disponible»; cálculo con stock de capital en CT 4 | IMD-24 |
| O4a | Faltan bases procesadas, resultados intermedios, conciliaciones y apéndices A, B, C | **Parcial** | Fuentes congeladas con SHA-256 (C4) y contrato (C5) hechos. Faltan traza (C6), informe y documento de diferencias (C11) | C6, C11 |
| O4b | JSON CGI 2024-T1 con fecha de publicación falsa y unidades incorrectas | **Hecho** (C3, PR #1) | `publication_date = None`, unidades por serie | — |
| O4c | EIR 68,9 con fórmula nueva y mismo resultado | **Hecho** (PR #4, #5) + **PR #15** | EIR desde EPH (38,91 % de la PEA, milei); el proxy queda rotulado «PROXY (not EPH)» | — |
| O4d | Índices fiscales y monetarios: distinguir observados de modelados | **Pendiente** | Auditar App A (CMPI, FPI y el «trimestre Milei» sintetizado en vivo, que se mezcla con las series). No estaba en la auditoría del Hito A | **Nueva** (propuesta: C9.1) |
| O4e | Interpolación de las series de explotación presentada como regularidad | **PR #15** | Serie modelada fuera de la UI (H6). Se elimina del código en C10 | C10 |

### Revisión del backtesting

| # | Punto | Estado | Qué falta | Tarea |
|---|---|---|---|---|
| B1 | Backtesting y Marxian Accounts con definiciones distintas (v 184,1 vs 155,3; s 177,6 vs 0; c −3,2 vs 203,2) | **PR #15** (ambos muestran «no disponible») | Mismo valor por el mismo motor (nivel 4) | C6–C10 · IMD-9, IMD-10 |
| B2 | c = VAB − v − s = OINS = −3,17, marcado «verificado» | **PR #15** | c = null; «Verificado» → Publicado/Calculado | C8.0 |
| B3 | s = 0 y c = VAB − RTA en Marxian Accounts | **Hecho** (C2) | — | — |
| B4 | La identidad c + v + s = VAB cierra por construcción | **PR #15** | Se quitaron `identity_value` y `ratio_sv` | C8.0 |
| B5 | Reparto del IMB con α no es capital variable | **PR #15** (rótulo) · **Bloqueado** (D1a/D1b) | α solo en «participación laboral ajustada (escenario)» | IMD-6, IMD-13 |
| B6 | Separar trabajo productivo e improductivo | **Bloqueado** | D2, decisión de Pablo y Cristian (la que más discusión va a generar) | IMD-14 |
| B7 | App C sigue con la matriz fiscal y «COU: Not Available» | **Hecho** (rótulo) · **Diferido** (COU) | Rehacer sobre el COU después del Hito A | IMD-26 |

### La propuesta (cinco puntos)

| # | Punto | Estado | Qué falta | Tarea |
|---|---|---|---|---|
| P1 | Una única cuenta de referencia 2024-T1 para todos los módulos | **Parcial** | Contrato y núcleo hechos (C5); motor (C6) bloqueado | C6 |
| P2 | Separar capa convencional de transformación marxista | **PR #15** (en la UI) · **Parcial** (motor) | La capa convencional ya se muestra sola; la capa marxista es Hito B | C6, CT 2 |
| P3 | «No disponible» para c, composición, tasa de ganancia y balances | **PR #15** en App B y Backtesting · **Hecho** en App C (PR #3) | Estados `no_disponible`/`parcial`/`escenario` en todos los KPI (C9) | C9 |
| P4 | Reconstruir la App C sobre las otras dos y el COU | **Diferido** | Después de la aceptación del Hito A | IMD-26, IMD-27 |
| P5 | Controles de integración y de definición económica (p. ej. test que falle si c sale de la distribución del VAB) | **Parcial** | Nivel 3 en C5 (11 contratos rotos); faltan las 5 pruebas negativas sobre el motor y el nivel 4 | C6, C10 · IMD-10 |

### Los nueve pasos de la especificación

| Paso | Contenido | Estado | Qué falta | Quién |
|---|---|---|---|---|
| 1 | Marco: 2024-T1, billones corrientes anualizados, versión y hash, total primero, serie original | **Hecho** | — (Q3, Q9, Q10, Q12) | Ambos |
| 2 | Congelar la línea base | **Hecho** | Tests de caracterización T01–T15 y golden | Ambos |
| 3 | Capa 1: VBP, CI, VAB, RA, IM, EBE, OINS al decimal; VBP = CI + VAB, VAB = RA + IM + EBE + OINS | **Hecho** en el contrato y la app (fichas VBP, PM, EF) | Que el motor lo calcule con traza (C6) | Pablo |
| 4 | Capa 2: fichas D1–D5 con opción base y alternativas | **Parcial** | D1a «propuesta» (ficha en PR #14). **Discrepancia:** el documento de Pablo marca D1 «decidida» con base α; la spec v0.2 tiene D1a = salario equivalente. D2, D3, D5 pendientes; D4 diferida | Pablo + Cristian |
| 5 | Indicadores con estado (calculable / referencia / no disponible) | **PR #15** en la UI; **Hecho** en el contrato | Que el motor devuelva el estado (C6, C7) | Ambos |
| 6 | Formato ejecutable (YAML) | **Parcial** | Contrato con validador; quedan los campos de D1a, Q8 y Q5 | Cristian · IMD-8 |
| 7 | Valores de referencia a mano (planilla independiente) | **Bloqueado** | Solo Pablo la arma; el agente no la genera | Pablo · IMD-7 |
| 8 | Motor único y tests de 4 niveles; diferencias con la línea base explicadas | **Parcial** | Niveles 1 y 3 hechos; motor (C6), nivel 2 en el motor, nivel 4 (C10), informe de diferencias (C11) | Cristian · IMD-9, IMD-10 |
| 9 | Criterios de aceptación y revisión conjunta | **Pendiente** | Sesión 3 cuando estén C6–C11 | Ambos · IMD-12 |

### Anexo: stock de capital

| # | Punto | Estado | Tarea |
|---|---|---|---|
| K1 | PIM sobre la FBKF del COU con tasas de depreciación por activo | **Diferido** | IMD-24 |
| K2 | Inventarios como capital circulante adelantado | **Diferido** | IMD-24 |
| K3 | Rotación del capital variable | **Diferido** | IMD-24 |
| K4 | p′ = s / (K + inventarios + v·rotación) en App B | **Diferido** (p′ hoy «no disponible») | IMD-24, IMD-23, IMD-25 |

### Fuera de la app

| # | Punto | Estado | Tarea |
|---|---|---|---|
| A1 | No publicar el artículo como investigación empírica terminada | **Acordado** | — |
| A2 | Posible trabajo metodológico sobre la arquitectura (implementado vs propuesto) | **Pendiente**, después de la aceptación del Hito A | IMD-28, IMD-22 |

## 2. Secuencia

1. **Ahora (sin esperar a nadie)**
   - Merge de PR #15 y pull en Emergent (preview). Producción sigue en IMD-39 (plazo 22-dic; si no, plan B con payloads precalculados).
   - **C9.1 nueva:** auditar App A (O4d): qué índices son observados, cuáles modelados, y rotular o retirar el «trimestre Milei» sintetizado.
   - **C7 parcial:** quitar `source=auto` (H4): que una pantalla no cambie de definición en silencio según haya datos.
2. **Con las respuestas de Pablo** (mensaje en curso)
   - D1a y la discrepancia D1 (α decidida vs salario equivalente propuesto) · Q8 (cobertura parcial) · Q5 (contribuciones patronales) · planilla de referencia.
   - Con eso se desbloquea **C6** (motor, controles, traza) → **C7** (puente `--app cuenta`) → **C8** completo (backtest consume el motor, α ∈ {0; 0,5; 1}, `trace`).
3. **Interfaz y refactor**
   - **C9**: cinco estados en los KPI, sin «BRIDGE LIVE» ni α fijos, testIds.
   - **C10**: eliminar `decompose_cgi_imo`, el 60/40 y la serie modelada del código; App B lee del motor; nivel 4 (Backtesting = Marxian Accounts).
   - **C11**: CI, informe con los 9 criterios enlazados a tests, documento de diferencias con la línea base.
4. **Sesión 3 con Pablo** (paso 9, IMD-12) → aceptación del Hito A.
5. **Después:** Hito B (D1b, D2, D3, D5, D6; IMD-13 a IMD-19) → CT 4 stock de capital y p′ (IMD-23 a IMD-25) → CT 5 App C sobre el COU (IMD-26, IMD-27) → artículo.

## 3. Para preguntarle a Pablo
- **D1:** en su tabla del paso 4, D1 figura «decidida» con base α (0; 0,5; 1). La spec v0.2 tiene D1a = salario equivalente por hora (ficha propuesta en PR #14). ¿Cuál queda como base del Hito A, y la otra como alternativa con su sensibilidad?
- Q8, Q5 y la planilla de referencia (ya en el mensaje).
- ¿Incluimos la auditoría de App A (O4d) en el Hito A o la dejamos para CT 5?
