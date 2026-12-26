# Cantillon Tracker en Cloud Run: Next.js (standalone) + motores Python en un solo contenedor.
# Los motores se lanzan como `python3 -m python.serve` y `python3 scripts/audit_2024q1.py`
# desde las rutas de la API (cwd = /app), así que python/, scripts/, data/, spec/ y lib/ van al lado de server.js.

# 1) Dependencias de Node
FROM node:22-bookworm-slim AS deps
WORKDIR /app
COPY package.json yarn.lock ./
RUN yarn install --frozen-lockfile --network-timeout 600000

# 2) Build de Next.js (output: 'standalone')
FROM node:22-bookworm-slim AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
RUN yarn build

# 3) Imagen final: Node + Python
FROM node:22-bookworm-slim AS run
WORKDIR /app
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-pip \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=8080 \
    HOSTNAME=0.0.0.0 \
    PYTHONDONTWRITEBYTECODE=1

# Servidor Next.js
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
# Logo, íconos e imágenes para compartir
COPY public ./public
# Motores y datos que leen (fuentes congeladas con SHA-256, contrato, dataset embebido)
COPY python ./python
COPY scripts ./scripts
COPY data ./data
COPY spec ./spec
COPY lib ./lib
# Fichas de decisión que lee el chat de estudio
COPY docs/hito_a/decisiones ./docs/hito_a/decisiones

RUN useradd --create-home --uid 10001 app && chown -R app /app
USER app
EXPOSE 8080
CMD ["node", "server.js"]
