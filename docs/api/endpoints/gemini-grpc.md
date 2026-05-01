# API gRPC interna: `GeminiAgentService`

## 1. Propósito
Proveer un canal eficiente entre backend Java y motor IA Python.

## 2. Contexto funcional
Se usa como contrato interno de alto rendimiento. Sus mensajes están definidos en `shared/proto/agent.proto`.

## 3. Responsabilidades
- Procesar texto (`ProcessText`).
- Procesar imagen (`ProcessImage`).
- Ejecutar tareas (`ExecuteTask`).
- Resolver chat (`Chat`).
- Exponer salud (`HealthCheck`).

## 4. Métodos

### `rpc ProcessText(TextRequest) returns (TextResponse)`
- Entrada: `prompt`, `metadata`.
- Salida: `result`, `success`, `error`.
- Riesgo: prompt injection / payload muy grande.

### `rpc ProcessImage(ImageRequest) returns (ImageResponse)`
- Entrada: `image_path`, `prompt`, `analysis_type`.
- Casos límite: archivo no existe, formato no soportado.

### `rpc ExecuteTask(TaskRequest) returns (TaskResponse)`
- Entrada: `task`, `context`, `tools`.
- Riesgo: instrucciones ambiguas de alto impacto.

### `rpc Chat(ConversationRequest) returns (ConversationResponse)`
- Entrada: `conversation_id`, `message`, `session_id`.
- Efecto secundario: persistencia de conversación.

### `rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse)`
- Estado actual: responde `healthy=true` fijo.
- Mejora recomendada: verificar dependencia DB + API provider.

## Seguridad e idempotencia
- gRPC actual en puerto inseguro (sin TLS).
- Métodos de generación no son idempotentes por naturaleza.
- `HealthCheck` sí es idempotente.

## Criterios de aceptación
- Cada método documenta contrato y riesgos.
- Se define objetivo de deadlines y códigos gRPC futuros.
