# TG — La tasa de ganancia de la industria en 2023

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27, chat) · Pablo (2026-12-27, informada por Cristian)

## Pregunta
¿Se publica la tasa de ganancia de la industria en 2023? ¿Con qué ganancia, qué capital fijo, qué precios, qué desgaste y qué rotación?

## Decisión
1. **Se publica solo como rango**, a la decena y dentro de «Experimental». El valor central no se muestra.
2. **Ganancia:** la del método de Iñigo Carrera (ficha MT): valor agregado menos desgaste y salarios, con un salario imputado a los no asalariados.
3. **Capital fijo:** la serie de Kejsefman y Maito (2022), llevada de 2020 a 2023 con la producción y el uso de la capacidad, como hacen ellos.
4. **Precios:** el medio del capital de las empresas, según el INDEC. Los extremos del rango valúan todo como equipos o todo como construcciones.
5. **Desgaste:** el nuestro (D4), igual que en la ficha MT.
6. **Rotación:** 6,6 vueltas por año.

La tasa es la ganancia dividida por el capital fijo más los insumos y salarios adelantados (gasto del año dividido por la rotación).

## Opciones descartadas
- No publicarla: había datos suficientes para un rango.
- La ganancia de Maito, que incluye el ingreso de los cuentapropistas: sube la tasa.
- Repartir la maquinaria del país según el valor agregado: le da poco capital a la industria frente a las dos fuentes de abajo.
- El desgaste de Caligaris y otros: baja la tasa. La tasa de depreciación de AFIP y las amortizaciones de las grandes empresas apoyan uno cercano al nuestro.

## Fundamento / evidencia
- Kejsefman y Maito (2022), Documento de Trabajo del CEP XXI N° 11: método (pp. 8-11 y 17), depreciación (p. 24), serie (cuadro 7, p. 55). Leído completo.
  Parten del stock de Coremberg (2009, CEPAL).
- Maito (2023), Documento de Trabajo del CEP XXI N° 19, p. 10: el peso de la industria en la inversión de las empresas, con datos de AFIP, es casi el mismo
  que el de esta serie en el capital de las empresas que mide el INDEC.
- Caligaris, Fitzsimons, Guevara y Starosta (2025), pp. 32-34 y cuadro 2, p. 39: método y rotación. Leído por extractos.
- **En contra:** el capital fijo no separa máquinas de edificios, y sus precios se movieron muy distinto desde 2004: de ahí sale casi todo el rango. La rotación
  es de Iñigo Carrera (2007); no se encontró una de 2023, aunque pesa poco. La serie termina en 2020. La publicación de Caligaris y otros da un valor cercano al
  extremo bajo, pero parte del mismo stock inicial: no es una comprobación independiente.

## Consecuencias
- Fuente nueva congelada: `anexo_aci.xlsx`. `scripts/transcribir_capital_industria.py` la pasa a `capital_industria.json`, con el uso de la capacidad del INDEC.
- `python/cuenta/marxista.py` agrega `ganancia_industria`; `publicacion.py`, `ganancia_industria`; el contrato de 2023, la sección del mismo nombre.
- Valen las condiciones de la ficha PUB: si un control falla, no se muestra ningún valor.

## Qué NO decide
- La tasa de ganancia de todo el país, la del agro ni la de cada rama industrial.
- La renta de la tierra. El reparto de la maquinaria entre ramas en c (D4) no cambia.

## Implementado en
`python/cuenta/publicacion.py`, `components/Cuenta2023.jsx`.
