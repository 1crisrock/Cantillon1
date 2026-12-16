# MN2 — Aperturas M/N pública-privada desde la serie CGI del INDEC

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)
- **Reemplaza a:** MN (si se aprueba)

## Pregunta
La ficha MN (aprobada el 15-dic-2026) dejó las aperturas `M_publica/M_privada` y `N_publica/N_privada` como `no_disponible`.
¿Se toman ahora de `serie_cgi_10_26.xls`, que las trae para todas las variables?
Origen: ficha MN; hallazgo del 15-dic-2026.

## Opciones consideradas
- (a) Tomar las aperturas de `serie_cgi_10_26.xls` para VAB, RTA, IMB, OINS, EBE, horas y puestos; se cargan aparte y no se suman al total.
- (b) Mantener MN: aperturas `no_disponible`.

## Decisión
Opción (a): las aperturas M/N pública-privada se toman de `serie_cgi_10_26.xls` para VAB, RTA, IMB, OINS, EBE, horas y puestos;
se cargan aparte y no se suman al total.
**No cubre:** D2/D5.

## Fundamento / evidencia
- `serie_cgi_10_26.xls` trae, en todas sus hojas (VAB, RTA, IBM, T-S, EEB, Puestos y Horas), las filas «Enseñanza pública», «Enseñanza privada»,
  «Servicios sociales y de salud públicos» y «Servicios sociales y de salud privados», además de M y N enteras.
- Nota del cuadro: «se considera sector público la letra L y la enseñanza y la salud públicas».
- La regla de D1a (`00_contexto.md`) usa la apertura privada en enseñanza y salud; con (b), D1a queda incompleta en M y N.
- Depende de que se congele el archivo (ficha Q4, opción a o b).

## Consecuencias
- Contrato: `ramas.aperturas.estado` deja de ser `no_disponible`; correspondencia de las aperturas.
- Código / commits: C6 (D1a por rama con apertura privada en M y N).
- Tests: control `agregacion` (las aperturas no se suman al total).
- UI / rotulado: cobertura de la participación laboral ajustada.

## Qué NO decide
D1a en sí ni D2/D5 (si la enseñanza y la salud públicas producen valor).

## Implementado en
—
