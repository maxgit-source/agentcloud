# Arquitectura de API - Detalle Completo

## 1. Visión General de la Arquitectura

### 1.1 Principios Arquitectónicos

La arquitectura de la API de AgentCloud se gobierna por los siguientes principios fundamentales que guían todas las decisiones de diseño e implementación:

**1.1.1 Separación de Responsabilidades (Separation of Concerns)**

Cada componente de la arquitectura tiene una responsabilidad única y bien definida. El REST Gateway no ejecuta lógica de negocio del agente, el gRPC Client no valida datos de usuario, y el servidor Python no expuesta HTTP directamente. Esta separación permite que cada componente evolucione independientemente dentro de sus límites.

**1.1.2 Ocultación de Información (Information Hiding)**

Los detalles de implementación internos (el uso de Gemini como modelo base, la persistencia en PostgreSQL, la topología exacta de la base de datos) están ocultos detrás de la API. Los clientes solo conocen el contrato HTTP y los contratos de datos documentados. Esto permite cambiar la implementación interna (por ejemplo, migrar de Gemini a GPT-4) sin afectar a los consumidores.

**1.1.3 contracts Primero (Contract-First)**

Los contratos (schemas de request/response, códigos de error, headers) se definen antes de la implementación. Esto permite que clientes y servidores evolucionen de forma independiente mientras respeten el contrato. Cualquier cambio que rompa compatibilidadbc se versiona explícitamente.

**1.1.4 Observabilidad (Observability)**

Cada request desde que entra al Gateway hasta que sale del servidor Python debe ser trazable mediante un trace_id. Métricas, logs y trazas están estructurados para permitir debugging y monitoreo efectivo.

**1.1.5 Fail Fast, Fail Gracefully**

Los errores se detectan lo más temprano posible (validación en Gateway) y se propagan con información suficiente para que el cliente pueda tomar acción. El sistema nunca debe responder con un error genérico "500 Internal Server Error" sin un trace_id asociado.

### 1.2 Distribución de Componentes

La arquitectura se distribuye en los siguientes componentes lógicos, cada uno corriendo en su propio proceso:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     COMPONENTE REST GATEWAY (Java/Spring Boot)                                │
│  ################################################################################# │
│  #                                                                                                      #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                      CONTROLADOR (AgentController)                       │                #
│  #    │  • Recibe requests HTTP                                                   │                #
│  #    │  • Valida headers de autenticación                                        │                #
│  #    │  • Delega al servicio                                                     │                #
│  #    └──────────────────────────────────────────────────���──────────────────────────┘                #
│  #                                             │                                                        #
│  #                                             ▼                                                        #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                       SERVICIO (AgentService)                                    │                #
│  #    │  • Traduce DTOs a mensajes gRPC                                                │                #
│  #    │  • Maneja errores genéricos                                                  │                #
│  #    │  • Loggea métricas                                                          │                #
│  #    └─────────────────────────────────────────────────────────────────────────────┘                #
│  #                                             │                                                        #
│  #                                             ▼                                                        #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                   gRPC CLIENT (Stub)                                           │                #
│  #    │  • Establece conexión con Python gRPC Server                                │                #
│  #    │  • Serializa mensajes Protocol Buffers                                       │                #
│  #    │  • Maneja timeouts y reintentos                                                 │                #
│  #    │  • Propaga metadatos (auth, trace_id)                                              │                #
│  #    └─────────────────────────────────────────────────────────────────────────────┘                #
│  #                                                                                                      #
│  ################################################################################# │
└─────────────────────────────────────────────────────────────────────────────────────────────────┬─────────────────────┘
                                                                                  │ gRPC (Protocol Buffers)
                                                                                  ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────┬─────────────────────┐
│                                    COMPONENTE gRPC SERVER (Python)                                 │
│  ################################################################################# │
│  #                                                                                                      #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                    HANDLERS gRPC (Implementación)                             │                #
│  #    │  • ChatHandler                                                              │                #
│  #    │  • TextHandler                                                             │                #
│  #    │  • ImageHandler                                                             │                #
│  #    │  • TaskHandler                                                             │                #
│  #    │  • HealthHandler                                                           │                #
│  #    └─────────────────────────────────────────────────────────────────────────────┘                #
│  #                                             │                                                        #
│  #                                             ▼                                                        #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                    LÓGICA DE NEGOCIO (Agente)                            │                #
│  #    │  • Procesamiento de prompts                                                  │                #
│  #    │  • Mantenimiento de historial                                             │                #
│  #    │  • Enriquecimiento                                                       │                #
│  #    └─────────────────────────────────────────────────────────────────────────────┘                #
│  #                                             │                                                        │
│  #                                             ▼                                                        #
│  #    ┌─────────────────────────────────────────────────────────────────────────────────────┐                #
│  #    │                    SERVICIOS EXTERNOS                                       │                #
│  #    │  • Gemini API (modelo de IA)                                            │                │
│  #    │  • PostgreSQL (persistencia)                                           │                #
│  #    └─────────────────────────────────────────────────────────────────────────────┘                #
│  #                                                                                                      #
│  ################################################################################# │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Comunicación entre Componentes

### 2.1 REST a gRPC

La comunicación entre el REST Gateway y el servidor gRPC sigue un patrón de traducción:

```
Request HTTP (JSON) → DTO Java → Mensaje Protobuf → Stub gRPC → Respuesta Protobuf → DTO Java → Response HTTP (JSON)
```

#### 2.1.1 Mapeo de Headers

El Gateway propaga los siguientes headers al servidor Python a través de metadata gRPC:

| Header HTTP | Metadata gRPC | Descripción |
|-----------|-------------|------------|
| `Authorization` | `authorization` | Token de autenticación |
| `X-Trace-ID` | `x-trace-id` | ID de trazabilidad |
| `X-Request-ID` | `x-request-id` | ID único del request |
| `X-Correlation-ID` | `x-correlation-id` | ID de correlación |

#### 2.1.2 Timeouts

| Operación | Timeout Default | Timeout Configurable |
|-----------|-----------------|---------------------|
| Chat | 30s | Sí |
| Text | 30s | Sí |
| Image | 60s | Sí |
| Task | 60s | Sí |
| Health | 5s | Sí |

#### 2.1.3 Reintentos

El cliente gRPC implementa reintentos automáticos para errores transitorios:

| Código de Error gRPC | Reintentos | Backoff |
|---------------------|------------|--------|
| UNAVAILABLE | 3 | Exponential |
| UNAUTHENTICATED | 0 | N/A |
| INTERNAL | 3 | Exponential |

### 2.2 gRPC Internals

#### 2.2.1 Protocol Buffers

Los mensajes Protocol Buffers se definen en `agent.proto`:

```protobuf
// Chat
message ChatRequest {
  string prompt = 1;
  string session_id = 2;
  string conversation_id = 3;
  map<string, string> metadata = 4;
}

message ChatResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}

// Text
message TextRequest {
  string prompt = 1;
  string operation = 2; // "summarize", "extract", "generate"
}

message TextResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
}

// Image
message ImageRequest {
  string image_path = 1;
  string prompt = 2;
}

message ImageResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
}

// Task
message TaskRequest {
  string task = 1;
  map<string, string> context = 2;
}

message TaskResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
}

// Health
message HealthCheckRequest {}

message HealthCheckResponse {
  string status = 1;
  string version = 2;
  map<string, string> services = 3;
}
```

#### 2.2.2 Servicios

```protobuf
service GeminiAgentService {
  rpc Chat(ChatRequest) returns (ChatResponse);
  rpc ProcessText(TextRequest) returns (TextResponse);
  rpc AnalyzeImage(ImageRequest) returns (ImageResponse);
  rpc ExecuteTask(TaskRequest) returns (TaskResponse);
  rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse);
}
```

## 3. Persistencia

### 3.1 Modelo de Datos

#### 3.1.1 Conversaciones

```
Tabla: conversations
├── id (UUID, PK)
├── session_id (VARCHAR, indexed)
├── created_at (TIMESTAMP)
├── updated_at (TIMESTAMP)
└── metadata (JSONB)

Tabla: conversation_messages
├── id (UUID, PK)
├── conversation_id (UUID, FK)
├── role (VARCHAR) -- "user" | "assistant"
├── content (TEXT)
├── created_at (TIMESTAMP)
└── metadata (JSONB)
```

#### 3.1.2 Sesiones

```
Tabla: sessions
├── id (UUID, PK)
├── user_id (VARCHAR, indexed)
├── created_at (TIMESTAMP)
├── last_accessed_at (TIMESTAMP)
├── expires_at (TIMESTAMP)
└── metadata (JSONB)
```

### 3.2 Acceso a Datos

El servidor Python accede a la base de datos directamente. No hay capa de acceso a datos expuesta a través de gRPC. Las conversaciones se persistan automáticamente después de cada interacción de chat.

## 4. Seguridad

### 4.1 TLS/gRPC

**Estado Actual**: gRPC sin TLS en redes internas.

**Estado Objetivo**: TLS mutuo (mTLS) para comunicación gRPC:

- El Gateway tiene un certificado de cliente.
- El Servidor verifica el certificado del Gateway.
- El Servidor tiene un certificado de servidor.
- El Gateway verifica el certificado del Servidor.

### 4.2 Autenticación HTTP

**Estado Actual**: Sin validación de autenticación en Gateway.

**Estado Objetivo**: JWT validado en Gateway con verificación de:
- Firma (HS256 o RS256)
- Expiración (`exp` claim)
- Emisor (`iss` claim)
- Audiencia (`aud` claim)
- Scopes (`scope` claim)

### 4.3 Rate Limiting

**Estado Actual**: Sin rate limiting implementado.

**Estado Objetivo**: Rate limiting por tiers:

- Token buckets por API key.
- Token sliding window por endpoint.
- Headers de respuesta: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.

## 5. Observabilidad

### 5.1 Métricas

#### 5.1.1 Métricas del Gateway

| Métrica | Tipo | Descripción |
|---------|------|-----------|
| `http_server_requests_seconds` | Histogram | Latencia de requests |
| `http_server_requests_total` | Counter | Total de requests por endpoint y código HTTP |
| `grpc_client_requests_seconds` | Histogram | Latencia de llamadas gRPC |
| `grpc_client_requests_total` | Counter | Total de llamadas gRPC por método y código |

#### 5.1.2 Métricas del Servidor Python

| Métrica | Tipo | Descripción |
|---------|------|-----------|
| `agent_requests_total` | Counter | Total de requests por tipo |
| `agent_latency_seconds` | Histogram | Latencia de procesamiento |
| `agent_model_invoke_seconds` | Histogram | Latencia de llamada a Gemini |
| `agent_conversations_total` | Gauge | Conversaciones activas |

#### 5.1.3 Métricas de Base de Datos

| Métrica | Tipo | Descripción |
|---------|------|-----------|
| `db_connections_active` | Gauge | Conexiones activas |
| `db_connections_idle` | Gauge | Conexiones inactivas |
| `db_query_duration_seconds` | Histogram | Duración de queries |

### 5.2 Logging

#### 5.2.1 Formato de Log

Todos los logs siguen el formato JSON estructurado:

```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "level": "INFO",
  "logger": "AgentController",
  "message": "Chat request processed",
  "trace_id": "abc-123-def",
  "session_id": "session-456",
  "endpoint": "POST /api/v1/agent/chat",
  "latency_ms": 150,
  "status_code": 200
}
```

#### 5.2.2 Niveles de Logging

| Nivel | Uso |
|-------|-----|
| DEBUG | Detalles de debugging (no en producción) |
| INFO | Eventos de Negocionormales |
| WARN | Condiciones anómalas que no rompen operación |
| ERROR | Errores que requieren atención |

### 5.3 Trazabilidad Distribuida

El trace_id se propaga a través de todos los componentes:

```
HTTP Request → Gateway (validate, log) → gRPC Call → Python (log, DB)
```

El trace_id:
- Se genera en Gateway si no está presente en headers.
- Se propaga en metadata gRPC.
- Se guarda en conversación DB.
- Se incluye en todas las métricas.
- Se incluye en todas las respuestas de error.

## 6. Manejo de Errores

### 6.1 Estrategia de errores en Gateway

1. **Validación de request**: Retorna 400 si válido falla.
2. **Autenticación**: Retorna 401 si falta token.
3. **Autorización**: Retorna 403 si scope insuficiente.
4. **Timeout de gRPC**: Retorna 504 si el servidor no responde.
5. **Error de gRPC**: Mapea códigos de error gRPC a HTTP.
6. **Error interno**: Retorna 500 con trace_id.

### 6.2 Mapeo de errores gRPC a HTTP

| Código gRPC | Código HTTP | Response Body |
|-------------|------------|--------------|
| OK | 200 | `{ "result": ..., "success": true }` |
| INVALID_ARGUMENT | 400 | `{ "error": { "code": "AGENT_VALIDATION_ERROR", ... } }` |
| NOT_FOUND | 404 | `{ "error": { "code": "AGENT_NOT_FOUND", ... } }` |
| UNAUTHENTICATED | 401 | `{ "error": { "code": "AGENT_UNAUTHORIZED", ... } }` |
| PERMISSION_DENIED | 403 | `{ "error": { "code": "AGENT_FORBIDDEN", ... } }` |
| RESOURCE_EXHAUSTED | 429 | `{ "error": { "code": "AGENT_RATE_LIMITED", ... } }` |
| INTERNAL | 500 | `{ "error": { "code": "AGENT_INTERNAL_ERROR", ... } }` |
| UNAVAILABLE | 503 | `{ "error": { "code": "AGENT_UNAVAILABLE", ... } }` |
| DEADLINE_EXCEEDED | 504 | `{ "error": { "code": "AGENT_UPSTREAM_TIMEOUT", ... } }` |

### 6.3 Estructura de respuesta de error

```json
{
  "error": {
    "code": "AGENT_VALIDATION_ERROR",
    "message": "El campo 'prompt' es obligatorio y debe tener entre 1 y 8000 caracteres",
    "details": [
      {
        "field": "prompt",
        "message": "Este campo es obligatorio",
        "type": "required"
      }
    ],
    "trace_id": "abc-123-def-456"
  }
}
```

## 7. Rendimiento y Escalabilidad

### 7.1 Conexiones

#### REST Gateway

- Pool de threads: configurable (default: 200)
- Keep-alive: enabled
- Max connections: 1000

#### gRPC Client

- Max concurrent calls: 100
- Max retry attempts: 3
- Connection timeout: 10s
- Keep-alive time: 30s

#### Servidor Python

- Workers: configurable
- Max connections: 100 por worker
- Timeout de lectura: 60s
- Timeout de escritura: 60s

### 7.2 Recursos

| Componente | CPU | Memoria |
|------------|-----|----------|
| Java Gateway | 2 cores | 2GB |
| Python gRPC | 2 cores | 2GB |
| PostgreSQL | 2 cores | 4GB |

### 7.3 Benchmarks Objetivo

| Operación | p50 | p95 | p99 |
|-----------|-----|-----|-----|
| Chat | 150ms | 300ms | 500ms |
| Text | 100ms | 250ms | 400ms |
| Image | 500ms | 1s | 2s |
| Task | 200ms | 400ms | 600ms |
| Health | 10ms | 20ms | 50ms |

## 8. Despliegue

### 8.1 Contenedores

Cada componente corre en su propio contenedor:

```
docker-compose.yml
├── java-gateway (Java/Spring Boot)
├── python-agent (Python/gRPC Server)
└── postgres (PostgreSQL)
```

### 8.2 health Checks

| Componente | health Endpoint |
|-----------|------------------|
| Java Gateway | `/actuator/health` |
| Python Agent | gRPC HealthCheck |
| PostgreSQL | `/health` |

### 8.3 Orquestación

Para producción, los componentes se orguestan con Kubernetes:

- Replicas del Gateway: 3
- Replicas del Agente: 5
- Auto-scaling basado en CPU (>70%)
- Liveness probe: `/actuator/health/liveness`
- Readiness probe: `/actuator/health/readiness`

## 9. Recuperación ante Fallos

### 9.1 Estrategias de Recuperación

| Escenario | Estrategia |
|-----------|------------|
| Gateway caído | Load balancer dirige a otras instancias |
| Agente Python caído | Retry en otra instancia |
| PostgreSQL caído | El agente cachea en memoria (limitado) |
| Gemini API caído | Retry con backoff, luego error |

### 9.2 Circuit Breaker

El Gateway implementa circuit breaker para el cliente gRPC:

- Failure threshold: 5 errores en 10s
- Recovery timeout: 30s
- Half-open: permite 1 request para probar

## 10. Notas de Implementación

### 10.1 Riesgos Actuales de Arquitectura

- **gRPC sin TLS**: La comunicación interna no está encriptada. En producción debe implementarse mTLS.
- **Manejo de errores homogéneo**: El Gateway retorna HTTP 200 con `success=false` en lugar de códigos HTTP apropiados.
- **DTO REST genérico**: Los DTOs tienen campos opcionales que no son consistentes entre operaciones.
- **Sin rate limiting**: No hay protección contra abuse.
- **Sin autenticación robusta**: Los endpoints no validan identidad.

### 10.2 Brechas Técnicas

Estas son las brechas identificadas entre el diseño y la implementación actual:

| Brecha | Prioridad | Estado |
|--------|----------|--------|
| TLS para gRPC | Alta | No implementado |
| Códigos HTTP correcto | Alta | Parcial |
| JWT auth | Alta | No implementado |
| Rate limiting | Media | No implementado |
| Circuit breaker | Media | No implementado |
| Métricas detalladas | Baja | Parcial |
| health completo | Baja | Parcial |

### 10.3 Plan de mitigation

**Fase 1** (Inmediata):
- Implementar códigos HTTP correctos.
- Añadir validación básica de JWT.

**Fase 2** (Corto plazo):
- Implementar TLS para gRPC.
- Implementar rate limiting básico.
- Implementar circuit breaker.

**Fase 3** (Medio plazo):
- Avanzar métricas con OpenTelemetry.
- health checks profundos.
- Auto-scaling.

## 11. Referencias

- [API Endpoints](./endpoints/agent-rest.md)
- [gRPC Integration](./integrations/grpc-integration.md)
- [Database Integration](./integrations/database-integration.md)
- [Error Handling](./errors/error-handling.md)
- [Authentication](./authentication/auth-flow.md)