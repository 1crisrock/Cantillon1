// Fichas de decisión que el chat puede leer (docs/hito_a/decisiones). Se leen del archivo: no hay una segunda copia.
import { readFile } from 'fs/promises'
import path from 'path'

// Solo las que ayudan a estudiar. Agregar una ficha = agregar una línea.
export const FICHAS = {
  ST: ['ST_base_teorica_shaikh_tonak.md', 'base teórica: Shaikh y Tonak'],
  D1a: ['D1a_reparto_ingreso_mixto.md', 'ingreso mixto y cuentapropistas en la participación laboral ajustada'],
  VAL: ['VAL_motor_convencional_2024T1.md', 'cómo se validó la participación laboral ajustada de 2024-T1, y sus límites'],
  D1b: ['D1b_cuentapropistas_cuenta_marxista.md', 'cuentapropistas en la cuenta marxista: capital variable y plusvalía'],
  RP: ['RP_repartidores_plataformas.md', 'repartidores de apps (PedidosYa, Rappi): asalariados encubiertos, y qué falta decidir'],
  D2: ['D2_trabajo_productivo.md', 'trabajo productivo e improductivo, con tabla por rama (los puntos 1 y 3 los reemplaza D2b)'],
  D2b: ['D2b_jefes_vigilancia_almacenaje.md', 'personal de producción: jefes, vigilancia y almacenaje quedan afuera'],
  D3: ['D3_otros_impuestos_e_inflacion.md', 'otros impuestos a la producción e impuesto inflacionario'],
  D4: ['D4_consumo_capital_fijo.md', 'depreciación (consumo de capital fijo)'],
  D4b: ['D4b_depreciacion_ingreso_mixto.md', 'depreciación contenida en el ingreso mixto: se resta una sola vez'],
  D5: ['D5_actividades_improductivas.md', 'salarios improductivos dentro de la plusvalía, con su apertura'],
  D5b: ['D5b_renglones_de_la_plusvalia.md', 'los siete renglones en que se abre la plusvalía'],
  D6: ['D6_contribuciones_patronales.md', 'contribuciones patronales en el capital variable'],
  LV: ['LV_lecturas_capital_variable.md', 'siete lecturas para calcular el capital variable: salarios, patrones, tope y otras'],
  PUB: ['PUB_publicacion_experimental_2023.md', 'por qué c, v y s de 2023 se publican como experimentales'],
  CIB: ['CIB_cierre_hito_b.md', 'cierre del Hito B: qué revisó una persona, qué falta y por qué 2023 sigue experimental'],
  DR: ['DR_excedente_por_rama.md', 'excedente que se queda cada rama: por qué no es una tasa de plusvalía'],
  MT: ['MT_otros_metodos_2023.md', 'la cuenta de 2023 con otros métodos: Maito e Iñigo Carrera'],
  TG: ['TG_tasa_ganancia_industria_2023.md', 'la tasa de ganancia de la industria en 2023, como rango'],
  O2a: ['O2a_impuestos_productos_plusvalia.md', 'IVA y retenciones en la plusvalía'],
  PC: ['PC_periodo_cuenta_marxista.md', 'por qué c, v y s empiezan por 2023 anual y no por 2024-T1'],
  Q15: ['Q15_desocupados_poblacion_flotante.md', 'ejército industrial de reserva: población flotante'],
  VBP: ['VBP_vbp_solo_anual.md', 'valor bruto de producción y consumo intermedio'],
}

export async function leerFicha(id, raiz = process.cwd()) {
  const ficha = Object.hasOwn(FICHAS, id) ? FICHAS[id] : null
  if (!ficha) return { error: `no existe la ficha '${id}'`, disponibles: Object.keys(FICHAS) }
  const texto = await readFile(path.join(raiz, 'docs/hito_a/decisiones', ficha[0]), 'utf-8')
  return {
    ficha: id,
    tema: ficha[1],
    aviso: 'Criterio del proyecto. Las cifras exploratorias de una ficha no son resultados: no las repitas.',
    // Los documentos internos enlazados no son públicos.
    texto: texto.split('\n').filter((l) => !l.includes('claude.ai/')).join('\n'),
  }
}
