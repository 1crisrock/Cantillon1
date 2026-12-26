// Llamadas a Gemini en Vertex AI por REST, sin dependencias. En Cloud Run el permiso sale de la cuenta de
// servicio (servidor de metadatos): no hay clave que guardar. En local: CHAT_GCP_TOKEN=$(gcloud auth print-access-token).

const METADATA = 'http://metadata.google.internal/computeMetadata/v1'
const MAX_RONDAS = 4

let cache = { token: null, vence: 0, proyecto: null }

async function metadata(ruta) {
  const r = await fetch(`${METADATA}/${ruta}`, {
    headers: { 'Metadata-Flavor': 'Google' },
    signal: AbortSignal.timeout(3000),
    cache: 'no-store',
  })
  if (!r.ok) throw new Error(`metadata ${ruta}: ${r.status}`)
  return r
}

async function credenciales() {
  const proyecto = process.env.GOOGLE_CLOUD_PROJECT || cache.proyecto
    || (await (await metadata('project/project-id')).text())
  cache.proyecto = proyecto
  if (process.env.CHAT_GCP_TOKEN) return { proyecto, token: process.env.CHAT_GCP_TOKEN }
  if (!cache.token || Date.now() > cache.vence) {
    const t = await (await metadata('instance/service-accounts/default/token')).json()
    cache = { ...cache, token: t.access_token, vence: Date.now() + (t.expires_in - 60) * 1000 }
  }
  return { proyecto, token: cache.token }
}

export async function llamarVertex(cuerpo, signal) {
  const { proyecto, token } = await credenciales()
  const modelo = process.env.CHAT_MODEL || 'gemini-3.8-flash'
  const url = `https://aiplatform.googleapis.com/v1/projects/${proyecto}/locations/global/publishers/google/models/${modelo}:generateContent`
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify(cuerpo),
    signal,
    cache: 'no-store',
  })
  if (!r.ok) throw new Error(`Vertex ${r.status}: ${(await r.text()).slice(0, 800)}`)
  return r.json()
}

// Conversa hasta tener texto. `herramientas`: { nombre: { declaracion, ejecutar(args) } }.
// Devuelve { texto, consultas: [{ herramienta, args, resultado }] }.
export async function conversar({ sistema, mensajes, herramientas, signal, llamar = llamarVertex }) {
  const contents = mensajes.map((m) => ({
    role: m.rol === 'tutor' ? 'model' : 'user',
    parts: [{ text: m.texto }],
  }))
  const consultas = []
  for (let ronda = 0; ronda <= MAX_RONDAS; ronda++) {
    const respuesta = await llamar({
      systemInstruction: { parts: [{ text: sistema }] },
      contents,
      tools: [{ functionDeclarations: Object.values(herramientas).map((h) => h.declaracion) }],
      // En la última ronda no puede pedir más herramientas: tiene que responder.
      toolConfig: { functionCallingConfig: { mode: ronda === MAX_RONDAS ? 'NONE' : 'AUTO' } },
      generationConfig: { maxOutputTokens: 4096, thinkingConfig: { thinkingLevel: 'LOW' } },
    }, signal)
    const candidato = respuesta.candidates?.[0]
    const partes = candidato?.content?.parts || []
    const pedidos = partes.filter((p) => p.functionCall)
    if (!pedidos.length) {
      const texto = partes.filter((p) => p.text && !p.thought).map((p) => p.text).join('').trim()
      if (!texto) throw new Error(`sin texto (${candidato?.finishReason || respuesta.promptFeedback?.blockReason || 'vacío'})`)
      return { texto, consultas, cortado: candidato.finishReason === 'MAX_TOKENS' }
    }
    // Se devuelve el contenido tal cual: Gemini exige recibir intactas sus thoughtSignature.
    contents.push(candidato.content)
    const resultados = []
    for (const { functionCall: f } of pedidos) {
      const h = Object.hasOwn(herramientas, f.name) ? herramientas[f.name] : null
      let resultado
      try {
        resultado = h ? await h.ejecutar(f.args || {}) : { error: `herramienta desconocida: ${f.name}` }
      } catch (e) {
        console.error('chat: falló la herramienta', f.name, String(e?.message || e).slice(0, 500))
        resultado = { error: 'la consulta falló: decí que el dato no se pudo leer' }
      }
      consultas.push({ herramienta: f.name, args: f.args || {}, resultado })
      resultados.push({ functionResponse: { ...(f.id ? { id: f.id } : {}), name: f.name, response: resultado } })
    }
    contents.push({ role: 'user', parts: resultados })
  }
  throw new Error('demasiadas consultas sin respuesta')
}
