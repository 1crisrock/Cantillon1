# 00 — Contexto, principios y alcance

Resumen operativo de la *Especificación de la cuenta de referencia 2024-T1 (v0.2)*. Si algo difiere, manda la especificación.

## Por qué existe

Hoy tres módulos calculan c, v y s con definiciones incompatibles para el mismo trimestre:

| Módulo | v | s | c | s/v | Cómo |
|---|---|---|---|---|---|
| Backtesting | 184,1 | 177,6 | −3,2 | 0,965 | v = RTA + 0,5·IMB; s = EBE + 0,5·IMB; c = VAB − v − s (= OINS) |
| Marxian Accounts | 155,3 | 0 | 203,2 | 0 | v = RTA; s sin dato → 0; c = VAB − RTA |
| App C | 43,9 | 34,9 | 5,2 | — | flujos fiscales reatribuidos a departamentos; COU no disponible |

(Backtesting y Marxian Accounts: billones de pesos anualizados. App C: acumulado del esquema fiscal, no comparable.)

El problema central **no es de programación**: `c` se calcula como residuo de la distribución del VAB, así que
`c + v + s = VAB` da siempre verde sin validar que `c` sea capital constante.

## Principios

1. Un único motor calcula los indicadores compartidos. Backtesting, Marxian Accounts y App C consumen sus salidas.
2. Lo no construido se muestra «no disponible». Nada se estima en silencio ni se reemplaza por cero.
3. Toda imputación es visible, versionada y auditable.
4. Las categorías marxistas salen de transformaciones aprobadas, no de residuos de la cuenta convencional.
5. Las decisiones teóricas se resuelven entre Pablo y Cristian; no las toma el motor ni los agentes.
6. La validación compara contra valores calculados de forma independiente (planilla de Pablo).

## Capas e hitos

1. **Cuenta convencional**: reproduce al decimal los agregados del INDEC (VAB, RTA, IMB, OINS, EBE, VBP, CI…).
2. **Transformación marxista**: decisiones D1a–D6.
3. **Integración**: fiscal/financiero + esquemas de reproducción.

- **Hito A**: capa 1 conciliada y reproducible con motor único. *Cerrarlo no habilita publicar c, v, s, s/v, tasa de ganancia ni balances de reproducción.*
- **Hito B**: primera transformación marxista con D1b–D6 aprobadas.

## Marco (paso 1 de la especificación)

| Convención | Acuerdo |
|---|---|
| Período | 2024-T1 (piloto) |
| Valoración | Pesos corrientes; VAB a precios básicos |
| Unidad | La declara cada variable (millones de pesos, miles de puestos, millones de horas) |
| Temporalidad | Cada variable declara si es **anualizada** o del trimestre; conversión a flujo trimestral (÷4) solo para flujos monetarios anualizados |
| Serie | Original, sin desestacionalizar |
| Versión | Por fuente: publicación, fecha de publicación, fecha de descarga, id de serie y SHA-256 |
| Agregación | Por rama desde el inicio; ramas A–P más «Sin distribuir»; subtotales y aperturas aparte |

Las cifras de 2024-T1 se revisaron: VAB a precios básicos = 340,5 (CGI jul-2024), 344,3 (informe de avance dic-2024), 358,5 (lo que hoy muestra el backtesting). **Toda comparación usa una versión congelada.**

## Indicadores y estados (paso 5)

| Indicador | Regla | Estado |
|---|---|---|
| Participación salarial | RTA / VAB (variante RTA / (VAB − OINS) rotulada como aprox. a costo de factores) | calculable |
| Benchmark de excedente | EBE / RTA (razón convencional bruta; no equivale a s/v) | referencia convencional |
| Participación laboral ajustada | (RTA + Σ_ramas IMB_trabajo) / VAB, según D1a; α ∈ {0; 0,5; 1} como escenarios | escenario |
| Consumo intermedio | CI = VBP − VAB_P tras conciliar (no agota c) | derivada |
| c, v, s, s/v, c/v, tasa de ganancia, balances de reproducción | — | **no disponible** |

## Decisiones (paso 4)

| ID | Pregunta | Opción base | Estado |
|---|---|---|---|
| D1a | Reparto convencional del ingreso mixto | Salario equivalente por hora y por rama, con tope en el IMB de la rama | Aprobada (17-dic-2026) |
| D1b | Ingreso de productores independientes en la cuenta marxista | Salario equivalente con tope a v, resto a s; renglón propio como sensibilidad | Aprobada (26-dic-2026), sin implementar |
| D2 | Trabajo productivo/improductivo | Shaikh-Tonak, con software incluido (se aparta) y almacenaje afuera (criterio propio); tabla por rama en D2, personal de producción en D2b | Aprobadas (D2, 23-dic; D2b, 26-dic-2026), sin implementar |
| D3 | Impuestos (OINS, IPN) | OINS dentro de s, a la vista; impuesto inflacionario afuera; IVA y retenciones en O2a | Aprobada (26-dic-2026), sin implementar |
| D4 | Consumo de capital fijo | Se resta la depreciación de las ramas productivas; la cuenta convencional sigue bruta | Aprobada (23-dic-2026), sin implementar |
| D5 | Actividades improductivas | Salarios improductivos dentro de s, con la apertura a la vista | Aprobada (26-dic-2026), sin implementar |
| D6 | Parte de la RTA que integra v | Remuneración total del personal de producción, con contribuciones patronales | Aprobada (26-dic-2026), sin implementar |

### Regla de D1a
Para cada rama j con horas válidas e ingreso mixto no negativo: `salario_equivalente = (RTA / HA) × HNA`;
`IMB_trabajo = min(salario_equivalente, IMB_j)`. El total es la suma de ramas (el mínimo no se reaplica al agregado).
Rama con IMB negativo, horas nulas o datos faltantes → «pendiente de regla o cobertura», **nunca 0**.
En enseñanza y salud se usa la apertura privada.

## Controles de la capa convencional (paso 3)

1. `carga_cgi`: VAB = RTA + IMB + OINS + EBE, por rama y total, con tolerancia declarada.
2. `entre_fuentes`: VAB_P = VAB, misma versión (si falla, **CI queda bloqueado**).
3. `precios_mercado`: PIB_PM = VAB_P + IPN (solo total).
4. `agregacion`: Σ ramas no superpuestas + «Sin distribuir» = total.
5. `cobertura`: toda rama tiene código y correspondencia.

Distinción clave: `VBP = CI + VAB_P` **no es un control de validez** (CI se define por esa resta); es una comprobación de ejecución.

## Pruebas negativas obligatorias (el conjunto de tests debe fallar cuando…)

1. `c` se calcula como `VAB − v − s`, aunque la igualdad cierre.
2. Un indicador `no_disponible` devuelve un número.
3. Se mezclan anualizado/trimestral, unidades, versiones o ramas superpuestas.
4. `c` incluye CCF mientras `s` conserva el excedente bruto que también lo contiene.
5. Cambiar α modifica algo distinto de los indicadores convencionales que dependen de D1a.

Cada prueba negativa se valida **primero fallando** (contra un contrato roto a propósito).

## Niveles de prueba

| Nivel | Comprueba |
|---|---|
| 1. Datos | Cada variable coincide con su archivo congelado y hash, con unidad y temporalidad correctas |
| 2. Contabilidad | Controles 1–5 con tolerancia declarada |
| 3. Definición económica | El grafo de operaciones ejecutadas (traza) coincide con el contrato; `c` nunca sale de la distribución del VAB; un no disponible devuelve nulo |
| 4. Integración | El mismo indicador da el mismo valor en Backtesting, Marxian Accounts y App C; la matriz fiscal queda separada de los esquemas de reproducción |

## Criterios de aceptación del Hito A

**Aceptado por Pablo y Cristian el 27-dic-2026** (ficha CIE; informe en `test_reports/hito_a.md`).

- [x] Todas las observadas reproducen sus archivos oficiales (fecha, versión, hash, ámbito, unidad).
- [x] Pasan los 5 controles con tolerancias explícitas.
- [x] CI disponible como derivada de una fuente de producción compatible, con trazabilidad.
- [x] Imputación convencional del ingreso mixto con método, cobertura, casos límite y sensibilidad.
- [x] Cada indicador tiene regla, requisitos, convención y estado; ninguno no disponible devuelve cifra.
- [x] D1a–D6 tienen ficha; las pendientes siguen abiertas; D2 tiene tabla por rama y convención.
- [x] Backtesting y Marxian Accounts coinciden en los indicadores compartidos; App C mantiene separados los flujos fiscales.
- [x] El motor coincide con los valores de referencia independientes; diferencias con la línea base explicadas.
- [x] Las pruebas negativas detectan residuos mal rotulados, duplicación de CCF, unidades incompatibles y discrepancias de ejecución.

## Fuera de alcance del Hito A

c, v, s, tasa de explotación, composición del capital, tasa de ganancia, stock de capital (inventario perpetuo), COU y departamentos de reproducción,
índice de ejército de reserva y módulo fiscal-monetario de App A (siguen funcionando sin cambios).
