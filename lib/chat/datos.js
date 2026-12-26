// Recorta el payload de Marxian Accounts (python -m python.serve --app b) para el chat.
// Acá no se calcula nada (regla 12 de AGENTS.md): se eligen campos y se rotulan con su estado.

const NO_DISPONIBLES = ['c', 'v', 's', 'rate_of_surplus_value', 'organic_composition', 'rate_of_profit']

export function recortarDatos(respuesta) {
  const { payload, period } = respuesta
  const conv = payload?.raw?.convencional || null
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
        participacion_salarial: 'RTA / VAB, proporción de 0 a 1',
      },
      estado: 'publicado por el INDEC',
      por_trimestre: conv.trimestral,
      promedio_del_periodo: {
        trimestres: conv.trimestres,
        participacion_salarial: conv.participacion_salarial,
        ebe_sobre_rta: conv.benchmark_ebe_rta,
        ebe_sobre_rta_estado: 'referencia convencional; no es la tasa de plusvalía',
        participacion_laboral_ajustada: conv.participacion_laboral_ajustada_alpha,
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
        promedio_del_periodo: eph,
        por_trimestre: (payload.reserveArmy || []).filter((r) => r.eph_raw).map((r) => ({ q: r.q, ...r.eph_raw })),
      }
    : { estado: 'no_disponible', motivo: 'no hay microdatos de la EPH para el período' }
  return datos
}
