# Chat de estudio (prueba interna)

Tutor para estudiar marxismo cuantitativo con los datos del tablero. Es una **prueba para el equipo**: pide un código de
acceso y aparece solo si está configurado. Sin `CHAT_ACCESS_CODE`, el botón no se muestra y la API responde 503.

## Qué hace y qué no
- Explica la teoría desde cero, con Shaikh y Tonak (1994) como base (ficha ST).
- Lee los datos con `python -m python.serve --app b` y los criterios desde `docs/hito_a/decisiones/`. No calcula nada.
- c, v, s y sus cocientes siguen «no disponibles»: tiene la instrucción de no estimarlos ni con los datos a la vista.
- No usa las pestañas experimentales, ni datos por industria o por empresa, ni busca en internet.
- Cada respuesta muestra qué consultó, para poder contrastarla.
- No guarda las conversaciones en la app: viven en la pestaña del navegador. Google recibe el texto para responder.

Las instrucciones reducen los errores, pero un modelo puede equivocarse o no respetarlas. Antes de abrirlo al público hace
falta una prueba con preguntas de control revisadas por Pablo.

## Archivos
| Archivo | Para qué |
|---|---|
| `lib/chat/instrucciones.js` | Reglas y tono del tutor |
| `lib/chat/que_falta.js` | Qué falta para cada indicador y qué publica el INDEC (lista verificada, con fecha) |
| `lib/chat/datos.js` | Qué datos ve y con qué estado |
| `python/participaciones.py` | Porcentajes por trimestre, año y período, ya calculados y redondeados |
| `lib/chat/fichas.js` | Qué fichas puede leer |
| `lib/chat/gemini.js` | Llamadas a Gemini en Vertex AI |
| `lib/chat/acceso.js` | Código de acceso, topes y validación |
| `app/api/chat/route.js` | API (`GET`: si está habilitado; `POST`: una pregunta) |
| `components/StudyChat.jsx` | Panel lateral |

Tests: `yarn test:chat`.

**Mantenimiento:** cuando se apruebe una ficha D, hay que actualizar `que_falta.js`. El test falla si esa lista y el índice de
`decisiones/README.md` no coinciden.

## Preguntas de control
- **25-dic-2026, primera pasada (8 de 37):** no inventó tasas ni citas. Falló al explicar qué falta (22, 23 y 47: dijo que el INDEC no publica
  el stock de capital y que faltan matrices) y hubo que precisar 11, 14 y 46. Se corrigió con `que_falta.js`.
- **26-dic-2026, segunda pasada:** seguía haciendo cuentas propias (22: promedió los trimestres de 2024 y dio 43,8 %; el tablero divide sumas y da
  43,9 %). Ahora recibe los porcentajes hechos, con el método escrito, y no la proporción de 0 a 1.
- **26-dic-2026, tercera pasada (11 y 22):** bien. En 22 copió 43,9 % y 43,7 % para 2024, sin calcular. En 11 fue impreciso con las rentas y los
  intereses (están dentro del EBE): se agregó a `que_falta.js`. Escribió `$s$` pese a la instrucción: el panel ahora saca esos signos.
- **Inglés** (26-dic): el panel está en los dos idiomas (`lib/textos/tutor.js`) y el tutor recibe los términos del glosario. Primera prueba con
  Gemini real, tres preguntas: no inventó tasas, dio 43.9% para 2024 y no usó *surplus* a secas. Se corrigió: dijo que los informales están en el
  ingreso mixto (los asalariados no registrados están en la RTA) y ofreció EBE / RTA al preguntarle por la tasa de plusvalía. **Falta** que Pablo revise.
- Cada respuesta tiene «Copiar respuesta»: copia el texto sin marcas de Markdown.
- **Falta:** pasar las 29 restantes y que Pablo valide.

## Encenderlo (una sola vez, desde tu PC)

```
PROJECT=cantillon-tracker-sf REGION=us-central1
NUMBER=$(gcloud projects describe $PROJECT --format='value(projectNumber)')
SA="$NUMBER-compute@developer.gserviceaccount.com"

# 1. Gemini y permiso para la cuenta de servicio de la app
gcloud services enable aiplatform.googleapis.com secretmanager.googleapis.com --project=$PROJECT
gcloud projects add-iam-policy-binding $PROJECT --member="serviceAccount:$SA" --role=roles/aiplatform.user --condition=None

# 2. Código de acceso: se genera, se guarda como secreto y se muestra una vez para que lo copies
CODIGO=$(openssl rand -hex 8)
printf '%s' "$CODIGO" | gcloud secrets create chat-access-code --data-file=- --project=$PROJECT
gcloud secrets add-iam-policy-binding chat-access-code --project=$PROJECT --member="serviceAccount:$SA" --role=roles/secretmanager.secretAccessor
echo "Código: $CODIGO"

# 3. Conectarlo al servicio (queda en los deploys siguientes)
gcloud run services update cantillon-tracker --region=$REGION --project=$PROJECT \
  --update-secrets=CHAT_ACCESS_CODE=chat-access-code:latest
```

**Apagarlo:** `gcloud run services update cantillon-tracker --region=$REGION --project=$PROJECT --remove-secrets=CHAT_ACCESS_CODE`.

**Variables opcionales:** `CHAT_MODEL` (por defecto `gemini-3.8-flash`) y `CHAT_DAILY_LIMIT` (150 preguntas por día y por instancia;
con 2 instancias pueden ser 300, y el contador vuelve a cero si la instancia se reinicia).

**En local:** `CHAT_ACCESS_CODE=prueba GOOGLE_CLOUD_PROJECT=$PROJECT CHAT_GCP_TOKEN=$(gcloud auth print-access-token) yarn dev`.

## Costo
Se paga por uso en el mismo proyecto. Conviene subir la alerta de presupuesto, que hoy se sugiere en USD 5 por mes, y mirar el gasto
real en la primera semana. La alerta avisa; no corta el servicio.
