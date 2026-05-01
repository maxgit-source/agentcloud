# Módulo API REST: `/api/v1/agent`

## 1. Propósito
Exponer una interfaz HTTP simple para consumir capacidades del agente sin acoplar al cliente al contrato gRPC.

## 2. Contexto funcional
La API REST es el punto de entrada para frontends, herramientas internas y orquestadores externos.

## 3. Responsabilidades
- Recibir solicitudes JSON.
- Mapearlas a llamadas del servicio Java.
- Retornar respuesta estructurada.
- Exponer health básico.

No debe:
- Ejecutar lógica de IA directamente.
- Persistir conversaciones por sí sola (delegado al agente Python).

## 4. Endpoints relacionados

### `POST /api/v1/agent/chat`
**Descripción:** envía un mensaje conversacional.
**Cuándo usarlo:** chat contextual multi-turno.
**Autenticación requerida:** actualmente no implementada (brecha).

**Body**
```json
{
  "prompt": "Resume este PR",
  "sessionId": "session-123",
  "conversationId": "conv-abc"
}
```

| Campo | Tipo | Obligatorio | Validaciones recomendadas |
|---|---|---:|---|
| prompt | string | Sí | 1..8000 chars |
| sessionId | string | No | patrón seguro `[a-zA-Z0-9-_]{1,128}` |
| conversationId | string | No | UUID o id estable |

**Respuesta exitosa**
- HTTP 200
```json
{
  "result": "Resumen generado...",
  "success": true,
  "error": "",
  "metadata": {}
}
```

**Errores esperados (objetivo)**
- 400 `AGENT_VALIDATION_ERROR`
- 503 `AGENT_UPSTREAM_UNAVAILABLE`
- 504 `AGENT_UPSTREAM_TIMEOUT`

**Efectos secundarios**
- Llama gRPC `Chat`.
- Puede generar registro de conversación en DB (lado Python).

**Idempotencia:** no idempotente.

### `POST /api/v1/agent/text`
Propósito: procesamiento textual sin semántica de sesión obligatoria.

### `POST /api/v1/agent/image`
Propósito: análisis de imagen usando `imagePath` y `prompt`.

### `POST /api/v1/agent/task`
Propósito: ejecución de tarea con contexto de pares clave-valor.

### `GET /api/v1/agent/health`
Propósito: salud mínima del servicio REST (actualmente retorna `OK`).

## Casos límite transversales
- `prompt` vacío.
- `imagePath` inexistente o no accesible en filesystem del contenedor.
- payload excesivo.
- caída de gRPC.
- timeout del modelo.

## Criterios de aceptación
1. Todos los endpoints documentan body, validaciones y errores.
2. Se define estrategia de códigos HTTP objetivo aunque hoy no esté implementada.
3. Se especifican efectos secundarios e idempotencia.

## Nota de consistencia
La implementación actual retorna 200 en la mayoría de fallos de negocio; esta documentación explicita el estado actual y el estado objetivo.
