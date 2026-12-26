// Recorta el payload de Marxian Accounts (python -m python.serve --app b) para el chat.
// Acá no se calcula nada (regla 12 de AGENTS.md): se eligen campos y se rotulan con su estado.

const NO_DISPONIBLES = ['c', 'v', 's', 'rate_of_surplus_value', 'organic_composition', 'rate_of_profit']

// El motor junta promedios del período con conteos y composición del último trimestre: acá se separan y se rotulan.
const DEL_ULTIMO = /_poblacion$|^Desglose_EIR$/
function separarEph(eph) {
  const partes = Object.entries(eph).filter(([k]) => k !== 'quarter_count')
  return {
    trimestres: eph.quarter_count,
    promedio_del_periodo: Object.fromEntries(partes.filter(([k]) => !DEL_ULTIMO.test(k))),
    solo_ultimo_trimestre: Object.fromEntries(partes.filter(([k]) => DEL_ULTIMO.test(k))),
  }
}

export function recortarDatos(respuesta) {
  const { payload, period } = respuesta
  const conv = payload?.raw?.convencional || null
  const partes = payload?.participaciones || null
  const eph = payload?.eph || null
  const datos = {
    periodo: period,
    fuente: 'INDEC, archivos congelados del proyecto',
    no_disponible: (payload?.kpis || [])
      .filter((k) => NO_DISPONIBLES.includes(k.key))
      .map((k) => ({ indicador: k.key, estado: 'no_disponible', requiere: k.requires || null })),
  }
  if (conv) {
    datos.cuenta_convencional = {
      unidad: 'millones de pesos corrientes, trimestres anualizados',
      nombres: {
        rta: 'remuneración al trabajo asalariado (no es v)',
        imb: 'ingreso mixto bruto (cuentapropistas)',
        ebe: 'excedente de explotación bruto (no es s)',
        oins: 'otros impuestos netos de subsidios a la producción',
        vab: 'valor agregado bruto a precios básicos',
        participacion_salarial: 'RTA / VAB: es la columna rta de participaciones_pct',
      },
      estado: 'publicado por el INDEC',
      // Los porcentajes vienen calculados y redondeados de python/participaciones.py. No se pasa la proporción de 0 a 1:
      // así el tutor no convierte ni redondea.
      participaciones_pct: partes,
      montos_por_trimestre: conv.trimestral.map(({ participacion_salarial, ...montos }) => montos),
      otros_indicadores_del_periodo: {
        ebe_sobre_rta: conv.benchmark_ebe_rta,
        ebe_sobre_rta_estado: 'referencia convencional; no es la tasa de plusvalía',
        participacion_laboral_ajustada_pct: (payload.kpis || []).find((k) => k.key === 'conv_part_ajust')?.value ?? null,
        participacion_laboral_ajustada_estado: `escenario con alfa = ${conv.alpha}`,
      },
      consumo_intermedio_2024: { valor: conv.ci_referencia_2024, estado: 'referencia anual 2024; no agota c' },
    }
  } else {
    datos.cuenta_convencional = {
      estado: 'no_disponible',
      motivo: payload?.raw?.convencional_nota || 'sin datos para el período',
    }
  }
  if (payload?.coverage) datos.cobertura = payload.coverage
  // Sin microdatos de la EPH, el índice del ejército de reserva es un proxy modelado: no se le pasa al chat.
  datos.mercado_de_trabajo = eph
    ? {
        estado: 'calculado con microdatos de la EPH (aglomerados urbanos)',
        ...separarEph(eph),
        por_trimestre: (payload.reserveArmy || []).filter((r) => r.eph_raw).map((r) => ({ q: r.q, ...r.eph_raw })),
      }
    : { estado: 'no_disponible', motivo: 'no hay microdatos de la EPH para el período' }
  return datos
}
