# D1a — Reparto convencional del ingreso mixto

- **Estado:** aprobada
- **Fecha:** 17-dic-2026
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Pablo por WhatsApp (17-dic-2026), transcripto por Cristian
- **Corrección:** 27-dic-2026, ficha CIE. Decía que el tope se activa en 10 ramas y aperturas; son 9. La decisión no cambia.

## Pregunta
¿Qué parte del ingreso mixto bruto (IMB) se trata como remuneración del trabajo en la capa **convencional** (participación laboral ajustada)?
Es una decisión convencional, distinta de D1b (el lugar de los productores independientes en la cuenta marxista).
Origen: `00_contexto.md` (tabla de decisiones y «Regla de D1a»); IMD-6 en Linear.

## Opciones consideradas
- (a) **Salario equivalente por hora y por rama, con tope en el IMB de la rama** (propuesta de la especificación):
  `IMB_trabajo_j = min((RTA_j / HA_j) × HNA_j, IMB_j)`; el total es la suma de ramas (el mínimo no se reaplica al agregado).
  En enseñanza y salud se usa la apertura privada; las públicas tienen IMB «no corresponde» (= 0, ficha NC).
- (b) Por puesto: `min((RTA_j / PA_j) × PNA_j, IMB_j)`.
- (c) Rendimiento imputado (reparto del IMB en proporción a la participación salarial de la rama).
- Escenarios α ∈ {0; 0,5; 1} (fracción fija del IMB a trabajo) como **sensibilidad**, no como método.

## Decisión
**(a) Salario equivalente por hora y por rama, con tope en el IMB de la rama**, como método de la participación laboral ajustada.
Los escenarios **α ∈ {0; 0,5; 1}** se muestran como **sensibilidad**, no como método.

Nota de la aprobación: la tabla del paso 4 de la devolución de Pablo marcaba D1 «decidida» con base α. Consultado el 17-dic, Pablo
confirmó salario equivalente como método y α como sensibilidad; esta ficha resuelve esa discrepancia. Casos límite y cobertura: ficha Q8.

## Fundamento / evidencia
Cálculo exploratorio con los datos congelados (`serie_cgi_10_26.xls`, 2024-T1, millones de pesos anualizados; **no es la cuenta**, la cuenta la calcula el motor en C6):
- IMB total 57,5 billones; IMB_trabajo con (a) **36,4 billones (63 % del IMB)**.
- Participación salarial (RTA/VAB) 43,3 %; **participación laboral ajustada con (a) 53,5 %**; con α = 0: 43,3 %; α = 1: 59,4 %.
- El tope en el IMB de la rama se activa en 9 de 18 ramas/aperturas en 2024-T1 (B, C, E, F, I, J, K, M privada, N privada) y en 404 de 756
  rama-trimestres de la serie: en esas ramas el salario equivalente supera al ingreso mixto.
- Casos límite (IMB < 0, horas asalariadas nulas con horas no asalariadas positivas): **ninguno** en los 42 trimestres (ver Q8).
- Las horas existen por rama desde el 15-dic (ficha Q4), por eso (a) es calculable; (b) también, con los puestos de la misma fuente.

## Consecuencias
- Contrato: `decisiones.D1a.estado` → aprobada; `variables.IMB_trabajo` ya declara la operación de (a) con insumos del mismo archivo.
- Código / commits: C6 (motor: D1a por rama, apertura privada en M y N).
- Tests: niveles 1–3; prueba negativa N5 (cambiar α solo afecta a los indicadores que dependen de D1a).
- UI / rotulado: participación laboral ajustada con su método.

## Qué NO decide
D1b ni D2–D6; la política de casos límite (Q8).

## Implementado en
—
