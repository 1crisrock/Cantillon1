# Q5 — Contribuciones patronales por rama (D6)

- **Estado:** aprobada
- **Fecha:** 17-dic-2026
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Pablo por WhatsApp (17-dic-2026), transcripto por Cristian

## Pregunta
¿Hay una apertura por rama de las contribuciones patronales, vigente para 2024? D6 la necesita para separar la parte de la RTA que integra v.
Origen: `04_preguntas_abiertas.md` (Q5): «si no, D6 queda con "RTA completa" y se rotula».

## Opciones consideradas
- (a) No hay fuente vigente: D6 queda con «RTA completa» y se rotula.
- (b) Usar una fuente por rama discontinuada (estructura de 2016) para 2024.
- (c) Seguir buscando (p. ej. consulta al INDEC).
- (d) **Boletín anual de Seguridad Social 2024 de ARCA** (encontrado el 17-dic): contribuciones **observadas**, mensuales,
  por sección CLAE (CIIU rev. 4), solo SIPA. Requiere tres decisiones propias (ver abajo): meses que forman 2024-T1,
  correspondencia CLAE (rev. 4) → ramas de la CGI (ClaNAE-97, rev. 3) y cobertura (SIPA ≠ RTA de la CGI).

## Decisión
**(d).** Para D6 se usan las contribuciones del Boletín anual de Seguridad Social 2024 de ARCA (cuadros 2.6 / 5.4), con:
- una **correspondencia explícita entre clasificadores** CLAE (CIIU rev. 4) → ramas de la CGI (ClaNAE-97, rev. 3), en ficha propia;
- **rótulo de cobertura**: contribuciones de asalariados registrados en el SIPA; la parte de la RTA fuera del SIPA (informales,
  cajas provinciales y municipales) no se desagrega ni se imputa.

Q5 **no bloquea el Hito A** (C6): D6 es del Hito B.

Quedan por decidir, en fichas nuevas, antes de implementar D6: la correspondencia CLAE → CGI y los meses que forman 2024-T1
(devengado: columnas febrero–abril, a confirmar).

## Fundamento / evidencia
Búsqueda del 16-dic en datos.gob.ar (series del INDEC y del Ministerio de Economía):
- `serie_cgi_10_26.xls` (CGI por rama) **no** abre las contribuciones: la RTA viene en una sola hoja.
- Series 326–328 (costo salarial, remuneración total y neta por sector, asalariados registrados del sector privado): **terminan en 2016-T4**.
  La diferencia costo salarial − remuneración total daría las contribuciones, pero no para 2024.
- Serie 142 (recursos tributarios, contribuciones patronales): vigente hasta 2026, pero **solo el total**, sin rama.
- (b) sería un valor estimado, que la regla 2 prohíbe en la cuenta.

Hallazgo del 17-dic: `Boletin-anualDiciembre2024conApertura.xls` (ARCA, «Boletín anual de Seguridad Social 2024»;
SHA-256 `34719f82aa4391c02e56c90130d183b984d8023c6622735accd48349fad8db67`; no congelado todavía).
- **Cuadro 2.6** «Contribuciones Seguridad Social según sector de actividad. Información SIPA», millones de pesos, enero a diciembre 2024,
  secciones A–S, TU y 1X (incluye la administración pública que declara al SIPA). **Cuadro 5.4**: lo mismo, solo sector privado.
  Cuadros 2.3 / 5.2 (masa salarial) y 2.5 / 5.3 (aportes) con la misma apertura.
- Nota (1) de los cuadros: «DDJJ presentadas en el mes indicado y el anterior, correspondientes al período cuyo vencimiento operó ese mes».
  El período de cada columna es entonces el **devengado del mes anterior** (*inferido*: el pico de julio, 2.006.182, sería el aguinaldo de junio).
  2024-T1 devengado = columnas **febrero, marzo y abril** (a confirmar).
- Exploratorio, no es un valor de la cuenta: contribuciones / masa salarial ≈ 14,7 % en el total (feb–abr), entre 7,6 % (Enseñanza, P)
  y 18,1 % (Construcción, F). Contribuciones feb–abr × 4 = 12,5 billones; masa salarial feb–abr × 4 = 84,8 billones,
  frente a una RTA de la CGI 2024-T1 de 155,3 billones: SIPA cubre ~62 % de la RTA (sin informales ni cajas provinciales/municipales).
- **Trampa de códigos:** la CGI usa letras ClaNAE-97 (rev. 3: D = industria, J = financiera, L = adm. pública) y ARCA usa CLAE (rev. 4:
  C = industria, K = financiera, O = adm. pública). Mismas letras, otro contenido. Hace falta una correspondencia explícita;
  algunas secciones rev. 4 se reparten entre varias ramas rev. 3 (J información y comunicaciones; M y N → K; E agua/residuos).

## Consecuencias
- Contrato: ninguna en el Hito A (D6 es del Hito B). **Q5 no debería bloquear C6**: confirmar con Pablo y sacarla de la lista de bloqueos.
- Si se elige (d): congelar el xls con su SHA-256 (regla 14), ficha de correspondencia CLAE → CGI, ficha de meses (devengado) y
  rótulo de cobertura (contribuciones de asalariados registrados en SIPA; el resto de la RTA sin desagregar, nunca imputado).
- Código / commits: Hito B.

## Qué NO decide
D6 en sí.

## Implementado en
—
