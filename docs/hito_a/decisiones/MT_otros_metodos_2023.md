# MT — La cuenta de 2023 con otros métodos

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27, chat) · Pablo (2026-12-27, informada por Cristian)

## Pregunta
¿Se muestra en la app la tasa de plusvalía de 2023 según otros métodos? ¿Cuáles, con qué definiciones y con qué rótulo?

## Decisión
1. **Qué se compara:** todo el país con Shaikh y Tonak y con Maito; la industria con esos dos y con Iñigo Carrera.
2. **Maito, desgaste de las viviendas:** se descuenta, como en el excedente neto de las cuentas nacionales.
3. **Desgaste de la industria:** el nuestro (D4) en los tres métodos, para que solo cambie el método.
4. **Rótulo:** dentro de «Experimental», «según el método de…», con la pregunta que responde cada uno y el enlace a la publicación. Se aclara que son
   cálculos propios y no cifras de esos autores.

## Definiciones
| | v | s |
|---|---|---|
| Shaikh y Tonak, con criterios del proyecto | personal de producción de ramas productivas + equivalente de cuentapropistas | valor nuevo − v |
| Maito | todas las remuneraciones | producto − remuneraciones − desgaste − impuestos netos a la producción |
| Iñigo Carrera (industria) | todas las remuneraciones + un salario medio por puesto no asalariado | valor agregado − desgaste − v |

## Opciones descartadas
- Llevar el método de Iñigo Carrera a todo el país: se aplica al agro y a la industria; extenderlo sería un invento nuestro.
- No descontar las viviendas en Maito: sube un poco la tasa.
- Usar en cada método el desgaste que estima su autor: mezcla la diferencia de método con la de datos.

## Fundamento / evidencia
- Caligaris, Fitzsimons, Guevara y Starosta (2025), REPBA 31: valor agregado menos capital fijo consumido y salarios (p. 21); salario imputado a los no
  asalariados (p. 28). Su cuadro 2 (p. 39) permite probar la regla: con su proporción de desgaste, nuestros datos dan casi su mismo cociente. Hay un test.
- Maito (2015), Ensayos de Economía 47: ganancias por resta desde el producto (anexo, p. 60) y excedente neto de operación (nota 8, p. 45).
- **En contra:** ninguno de los dos publica esta tasa con estas cuentas: el cociente s / v es nuestro. Maito no se puede comprobar en 2023, porque su serie
  termina en 2011, y en su artículo sobre la industria usa otras fuentes. Los textos se consultaron por extractos.
- **Desgaste de la industria:** el nuestro es cerca de la mitad del que estiman Caligaris y otros, como proporción del valor agregado. Nosotros repartimos la
  maquinaria según el valor agregado; ellos proyectan una serie de la industria. Si el nuestro fuera bajo, la tasa del país cambiaría poco: quedaría dentro del
  rango que ya se publica (variante `maquinaria`). El excedente por rama (DR) no cambia, porque no descuenta desgaste.

## Consecuencias
- `python/cuenta/marxista.py` agrega `otros_metodos` y `desgaste_industria`; `publicacion.py`, `metodos`; el contrato de 2023, la sección `otros_metodos`.
- Valen el rótulo y las condiciones de la ficha PUB. Las tasas van redondeadas a la decena.

## Qué NO decide
- La tasa de ganancia, la renta de la tierra ni la rotación del capital.
- Cambiar el reparto de la maquinaria entre ramas (D4).

## Implementado en
`python/cuenta/publicacion.py`, `components/Cuenta2023.jsx`.
