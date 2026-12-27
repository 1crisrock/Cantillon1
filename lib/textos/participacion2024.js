// Textos de la participación laboral ajustada de 2024-T1 (components/Participacion2024.jsx). Los números los emite python/cuenta/convencional.py.
export const TEXTOS_PARTICIPACION_2024 = {
  es: {
    titulo: 'Participación laboral ajustada, primer trimestre de 2024',
    insignia: 'Validada para este trimestre',
    intro: 'La participación salarial cuenta solo a los asalariados. Pero los cuentapropistas también trabajan, y el INDEC publica su ingreso mezclado: una parte paga su trabajo y otra, su capital. Esta cuenta estima la parte del trabajo, rama por rama.',
    cargando: 'Calculando la participación laboral ajustada…',
    sinValores: 'La participación laboral ajustada no está disponible: algún control no pasó o no se pudo calcular.',
    medidas: {
      salarial: ['Participación salarial', 'Remuneración de los asalariados, sobre el valor agregado'],
      ajustada: ['Participación laboral ajustada', 'Lo mismo, más la parte del ingreso mixto que corresponde al trabajo'],
    },
    parrafos: [
      'Cómo se calcula: a cada hora de trabajo no asalariado se le asigna lo que gana, en promedio, una hora asalariada de la misma rama. Si eso supera el ingreso mixto de la rama, se usa el ingreso mixto. Así, {x} de los {y} billones de pesos de ingreso mixto se cuentan como trabajo.',
      'Cubre el {cobertura} del valor agregado. De ese total, el {sin} corresponde a actividades donde no hay ingreso mixto, como la administración, la enseñanza y la salud públicas.',
      'No es el capital variable: cuenta a todos los trabajadores, productivos e improductivos, y sale del valor agregado convencional.',
    ],
    sensibilidad: {
      titulo: 'Cuánto cambia según el criterio',
      bajada: 'En vez de calcular rama por rama, se puede suponer una proporción fija del ingreso mixto. Sirve para comparar; no es el método elegido.',
      columnas: ['Criterio', 'Participación laboral'],
      metodo: 'Salario equivalente por rama (método elegido)',
      lista: { 0: 'Nada del ingreso mixto es trabajo (α = 0)', 0.5: 'La mitad es trabajo (α = 0,5)', 1: 'Todo es trabajo (α = 1)' },
    },
    nota: 'Cálculo propio con datos del INDEC, en pesos corrientes y con el trimestre anualizado; no es una cifra del INDEC. «Validada» quiere decir que coincide con una planilla que armó el economista del proyecto. Para armarla miró el repositorio y usó una inteligencia artificial, así que no es una verificación del todo independiente. Vale solo para este trimestre.',
    fichas: ['Cómo se eligió el método', 'Cómo se validó'],
  },
  en: {
    titulo: 'Adjusted labor share, first quarter of 2024',
    insignia: 'Validated for this quarter',
    intro: 'The wage share counts employees only. But own-account workers also work, and INDEC publishes their income as a mix: part of it pays for their labor and part for their capital. This calculation estimates the labor part, industry by industry.',
    cargando: 'Computing the adjusted labor share…',
    sinValores: 'The adjusted labor share is not available: a check failed or it could not be computed.',
    medidas: {
      salarial: ['Wage share', 'Compensation of employees, over value added'],
      ajustada: ['Adjusted labor share', 'The same, plus the part of mixed income that corresponds to labor'],
    },
    parrafos: [
      'How it is computed: each hour worked by the self-employed is assigned what an employee earns per hour, on average, in the same industry. If that exceeds the mixed income of the industry, mixed income is used. In this way, {x} of the {y} trillion pesos of mixed income count as labor.',
      'It covers {cobertura} of value added. Of that total, {sin} corresponds to activities with no mixed income, such as public administration, public education and public health.',
      'It is not variable capital: it counts all workers, productive and unproductive, and it starts from conventional value added.',
    ],
    sensibilidad: {
      titulo: 'How much it changes with the criterion',
      bajada: 'Instead of computing it industry by industry, a fixed share of mixed income can be assumed. This is for comparison; it is not the chosen method.',
      columnas: ['Criterion', 'Labor share'],
      metodo: 'Equivalent wage by industry (chosen method)',
      lista: { 0: 'None of mixed income is labor (α = 0)', 0.5: 'Half of it is labor (α = 0.5)', 1: 'All of it is labor (α = 1)' },
    },
    nota: 'Our own calculation with INDEC data, in current pesos and with the quarter annualized; it is not an INDEC figure. “Validated” means that it matches a spreadsheet built by the project’s economist. He consulted the repository and used an artificial intelligence to build it, so it is not a fully independent verification. It holds for this quarter only.',
    fichas: ['How the method was chosen (in Spanish)', 'How it was validated (in Spanish)'],
  },
}
