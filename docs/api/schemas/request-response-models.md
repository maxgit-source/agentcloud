# Modelos request/response

## AgentRequest (REST)
Campos actuales: `prompt`, `task`, `sessionId`, `conversationId`, `imagePath`, `context`.

## AgentResponse (REST)
Campos: `result`, `success`, `error`, `metadata`.

## Protobuf gRPC
Ver `shared/proto/agent.proto` para mensajes `Text*`, `Image*`, `Task*`, `Conversation*`, `HealthCheck*`.

## Reglas recomendadas
- Definir tamaños máximos por campo.
- Definir campos obligatorios por endpoint, no solo por DTO genérico.
- Añadir `trace_id` y `error_code` estandarizado.
