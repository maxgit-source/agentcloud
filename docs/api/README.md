# API de AgentCloud - Documentación Integral

## 1. Propósito y Visión

### 1.1 Propósito General

La API de AgentCloud constituye la barrera de comunicación entre los clientes externos y las capacidades cognitivas del agente. Su propósito fundamental es transformar necesidades de negocio en operaciones ejecutables, seguras y observables, abstrayendo la complejidad técnica subyacente (gRPC interno, modelos de IA, bases de datos) detrás de contratos HTTP estables y bien definidos.

La API está diseñada bajo el principio de **ocultación de tecnología**: los clientes no necesitan conocer que existe una capa gRPC entre el REST y el agente Python, ni que el agente utiliza Gemini como modelo base, ni que las conversaciones se persisten en PostgreSQL. Esta abstracción permite evolucionar la implementación interna sin afectar a los consumidores.

### 1.2 Objetivos Técnicos

La API persigue los siguientes objetivos técnicos:

- **Contratos estables**: Cada endpoint tiene un contrato de request y response documentado, versionado y versionable. Los cambios retrocompatibles nunca rompen clientes existentes.
- **Seguridad por diseño**: Autenticación, autorización y validación son preocupaciones de primera clase, no introducidas tardíamente.
- **Observabilidad**: Cada request incluye o permite关联 un trace_id para trazabilidad extremo a extremo.
- **Manejo de errores estructurado**: Todos los errores siguen una taxonomía conocida, con códigos específicos y mensajes accionables.
- **Rate limiting y cuotas**: El sistema protege sus recursos internos mediante límites claros y documentados.
- **Documentación living**: Esta documentación evoluciona con el código y sirve como fuente de verdad.

### 1.3 Alcance Funcional

La API proporciona las siguientes capacidades funcionales:

| Capacidad | Descripción | Endpoint principal |
|----------|-----------|----------------|
| Chat conversacional | Interacción multi-turno con memoria de sesión | `POST /api/v1/agent/chat` |
| Procesamiento de texto | Transformación, extracción o generación textual | `POST /api/v1/agent/text` |
| Análisis de imágenes | Visión por computadora con prompting | `POST /api/v1/agent/image` |
| Ejecución de tareas |任务的 contexto con pares clave-valor | `POST /api/v1/agent/task` |
| Verificación de salud | Health check de la cadena completa | `GET /api/v1/agent/health` |

### 1.4 Fuera del Alcance Actual

Los siguientes elementos están fuera del alcance de la versión actual de la API y se documentan como futuro:

- Streaming bidireccional de respuestas (token-by-token)
- Gestión multi-tenant formal con aislamiento de datos
- Políticas de permisos por recurso granular (RBAC completo)
- Webhooks para eventos asíncronos
- Batch processing de múltiples imágenes
- Fine-tuning de modelos vía API

## 2. Arquitectura General

### 2.1 Topología de Componentes

La API sigue una arquitectura de tres capas con comunicación síncrona:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      CLIENTE EXTERNO                              │
│              (Frontend, Webhooks, Orquestadores)                     │
└────────────────────────────────────────┬────────────────────────────────┘
                                         │ HTTP/1.1 o HTTP/2
                                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   REST GATEWAY (Java/Spring)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐   │
│  │ Controller │→ │  Services  │→ │ gRPC Client (stub)   │   │
│  │   Layer   │  │   Layer   │  │                   │   │
│  └─────────────┘  └─────────────┘  └─────────┬───────────┘   │
└────────────────────────────────────────┬──────────────────────────────┘
                                         │ gRPC (Protocol Buffers)
                                         ▼
┌───────────────────────────────────────────────────────────────────┐
│                gRPC SERVER (Python)                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐   │
│  │  Handlers  │→ │  Business  │→ │ External Services   │   │
│  │   Layer   │  │   Logic   │  │ (Gemini/Postgres)  │   │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Responsabilidades por Capa

#### 2.2.1 REST Gateway (Java)

El Gateway es responsable de:

- Exponer endpoints HTTP según especificación OpenAPI/REST.
- Validar request bodies contra esquemas definidos.
- Autenticar y autorizar requests entrantes.
- Traducir payloads REST a mensajes gRPC.
- Manejar errores y mapear a respuestas HTTP apropiadas.
- Registrar logs de acceso y métricas.
- Aplicar rate limiting y cuotas.

No debe:

- Ejecutar lógica de negocio relacionada con IA.
- Conocer detalles internos de implementación del agente Python.
- Persistir conversaciones directamente (delega a Python).

#### 2.2.2 gRPC Client (Java)

El cliente gRPC es responsable de:

- Establecer y mantener conexiones con el servidor Python.
- Serializar mensajes de request usando Protocol Buffers.
- Deserializar respuestas.
- Manejar timeouts y reintentos a nivel de transporte.
- Propagar metadatos (auth, trace_id) a través de metadata headers.

#### 2.2.3 gRPC Server (Python)

El servidor gRPC es responsable de:

- Implementar los servicios definidos en el proto.
- Ejecutar lógica de negocio del agente.
- Integrar con modelos de IA (Gemini).
- Persistir datos conversacionales.
- Manejar errores de negocio específicos.

### 2.3 Flujo de Request Típico

A continuación se describe el flujo completo para un request típico al endpoint de chat:

```
1. Cliente envía POST /api/v1/agent/chat con JSON body.
2. REST Gateway recibe request en AgentController.
3. Se valida JWT (si está implementado) y permissions.
4. Se valida request body contra esquema:
   - prompt obligatorio (1-8000 chars)
   - sessionId válido si presente
   - conversationId válido si presente
5. Se crea el AgentRequest para el servicio.
6. El servicio construye el mensaje gRPC.ChatRequest.
7. El gRPC client envía el mensaje al servidor Python.
8. El servidor Python:
   a) Procesa el prompt con Gemini.
   b) Mantiene historial de conversación.
   c) Devuelve el texto de respuesta.
9. El gRPC client recibe el ChatResponse.
10. El servicio mapea a AgentResponse.
11. El Controller devuelve HTTP 200 con JSON.
```

## 3. Convenciones de la API

### 3.1 Formato de URLs

Todas las URLs de API siguen estas convenciones:

- Prefijo base: `/api/v1/agent`
- Nombres de recursos en kebab-case.
- Verbos HTTP: GET (recuperar), POST (crear), PUT (reemplazar), PATCH (actualizar parcialmente), DELETE (eliminar).
- Filtrado mediante query params: `?status=active`
- Paginación: `?page=1&size=20`
- Ordenamiento: `?sort=created_at,desc`

### 3.2 Formato de JSON

El JSON sigue convenciones específicas:

- Nombres de campos en snake_case: `conversation_id`, `created_at`.
- Dates en ISO 8601: `2024-01-15T10:30:00Z`.
- Durations como segundos (integer) o ISO 8601 duration.
- Monetary amounts como objetos con `amount` y `currency`: `{"amount": 1000, "currency": "USD"}`.
- Arrays vacíos son `[]`, no `null`.
- Booleanos son `true` o `false`, sin comillas.

### 3.3 Encabezados Estándar

| Encabezado | Descripción | Obligatorio |
|----------|-----------|-----------|
| `Content-Type` | `application/json` | Sí |
| `Accept` | `application/json` | Recomendado |
| `Authorization` | `Bearer <token>` | Según endpoint |
| `X-Trace-ID` | Identificador de trazabilidad | Recomendado |
| `X-Request-ID` | ID de request único | Recomendado |
| `X-Correlation-ID` | ID para correlación de requests | Recomendado |
| `User-Agent` | Identificación del cliente | Recomendado |

### 3.4 Códigos de Estado HTTP

La API utiliza los siguientes códigos de estado:

| Código | Significado | Uso |
|--------|------------|-----|
| 200 | OK | Respuesta exitosa |
| 201 | Created | Recurso creado exitosamente |
| 204 | No Content | delete exitoso sin cuerpo |
| 400 | Bad Request | Validación fallida |
| 401 | Unauthorized | Autenticación faltante o inválida |
| 403 | Forbidden | Sin permisos para el recurso |
| 404 | Not Found | Recurso no existe |
| 409 | Conflict | Conflicto de estado |
| 422 | Unprocessable Entity | Negocio rules violadas |
| 429 | Too Many Requests | Rate limit excedido |
| 500 | Internal Server Error | Error inesperado |
| 502 | Bad Gateway | gRPC upstream no responde |
| 503 | Service Unavailable | Servicio temporalmente no disponible |
| 504 | Gateway Timeout | Timeout en upstream |

### 3.5 Versionado

- La versión mayor está en la URL: `/api/v1/` indica versión 1.
- La versión menor (patch) se indica en el header `Accept-Version` o query param `?v=1.2`.
- Los cambios retrocompatibles no requieren cambio de versión.
- Los cambios que rompen compatibilidadbc incrementan la versión mayor.

### 3.6 Rate Limiting

Los límites de rate limiting actuales:

| Tier | Límite | Ventana |
|------|--------|---------|
| Free | 10 req/min | Minuto |
| Basic | 60 req/min | Minuto |
| Premium | 300 req/min | Minuto |
| Enterprise | Custom | Custom |

Los límites se aplican por API key y endpoint. El header `X-RateLimit-Remaining` indica requests restantes.

## 4. Códigos de Error

### 4.1 Estructura de Error

Todos los errores siguen esta estructura:

```json
{
  "error": {
    "code": "AGENT_VALIDATION_ERROR",
    "message": "El campo 'prompt' es obligatorio",
    "details": [
      {
        "field": "prompt",
        "message": "Este campo es obligatorio",
        "type": "required"
      }
    ],
    "trace_id": "abc-123-def"
  }
}
```

### 4.2 Códigos por Categoría

#### Errores de Cliente (4xx)

| Código | HTTP | Descripción |
|--------|------|------------|
| AGENT_VALIDATION_ERROR | 400 | Validación de request fallida |
| AGENT_INVALID_FORMAT | 400 | Formato de payload inválido |
| AGENT_TOO_LARGE | 413 | Payload excede límite |
| AGENT_UNAUTHORIZED | 401 | Autenticación requerida/fallida |
| AGENT_FORBIDDEN | 403 | Permisos insuficientes |
| AGENT_NOT_FOUND | 404 | Recurso no encontrado |
| AGENT_CONFLICT | 409 | Estado conflicto |
| AGENT_RATE_LIMITED | 429 | Rate limit excedido |

#### Errores de Servidor (5xx)

| Código | HTTP | Descripción |
|--------|------|------------|
| AGENT_INTERNAL_ERROR | 500 | Error inesperado |
| AGENT_NOT_IMPLEMENTED | 501 | Feature no implementada |
| AGENT_UNAVAILABLE | 503 | Servicio no disponible |
| AGENT_UPSTREAM_TIMEOUT | 504 | Timeout en upstream |
| AGENT_UPSTREAM_UNAVAILABLE | 502 | gRPC no disponible |

#### Errores de Negocio

| Código | HTTP | Descripción |
|--------|------|------------|
| AGENT_MODEL_ERROR | 422 | Error en modelo de IA |
| AGENT_SESSION_EXPIRED | 410 | Sesión expirada |
| AGENT_IMAGE_NOT_FOUND | 404 | Imagen no encontrada |
| AGENT_QUOTA_EXCEEDED | 422 | Cuota excedida |

## 5. Autenticación y Autorización

### 5.1 Autenticación

La API soporta autenticación mediante API Key y JWT:

#### API Key

```bash
curl -H "X-API-Key: sk-xxx" https://api.agentcloud.ai/api/v1/agent/chat
```

La API key se pasa en header `X-API-Key`. Para producción, usar JWT.

#### JWT (Bearer Token)

```bash
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." https://api.agentcloud.ai/api/v1/agent/chat
```

El JWT contiene:

- `sub`: identificador de usuario
- `exp`: fecha de expiración
- `scope`: permisos concedidos
- `tenant_id`: identificador de tenant (si multi-tenant)

### 5.2 Scopes Disponibles

| Scope | Descripción |
|-------|-----------|
| `agent:chat` | Chat conversacional |
| `agent:text` | Procesamiento de texto |
| `agent:image` | Análisis de imágenes |
| `agent:task` | Ejecución de tareas |
| `agent:admin` | Administración |

### 5.3 Autorización

Los scopes del token determinan acceso a endpoints. Falta de scope retorna 403 Forbidden.

## 6. Endpoints

### 6.1 Chat

- `POST /api/v1/agent/chat` - Chat conversacional multi-turno

### 6.2 Texto

- `POST /api/v1/agent/text` - Procesamiento de texto

### 6.3 Imagen

- `POST /api/v1/agent/image` - Análisis de imagen

### 6.4 Tarea

- `POST /api/v1/agent/task` - Ejecución de tarea

### 6.5 Health

- `GET /api/v1/agent/health` - Verificación de salud

## 7. Métricas y Observabilidad

### 7.1 Métricas Disponibles

| Métrica | Descripción |
|---------|-----------|
| `api_requests_total` | Total requests por endpoint |
| `api_latency_seconds` | Latencia por endpoint |
| `api_errors_total` | Errors por código |
| `api_rate_limit_exceeded` | Rate limit excedido |

### 7.2 Trace ID

El trace_id permite correlacionar logs entre componentes:

```
X-Trace-ID: abc123-def456-ghi789
```

El trace_id se propaga desde REST hasta gRPC hasta la base de datos.

## 8. SLA y Support

### 8.1 Acuerdos de Servicio

| Métrica | Objetivo |
|---------|---------|
| Disponibilidad | 99.9% |
| Latencia p99 | < 500ms |
| Tiempo de respuesta | < 4 hours |

### 8.2 Canales de Soporte

- Email: support@agentcloud.ai
- Status page: status.agentcloud.ai
- Documentación: docs.agentcloud.ai

## 9. Changelog

### Versión 1.0.0 (2024-01-15)

- Lanzamiento inicial de la API.
- Endpoints: chat, text, image, task, health.
- Autenticación básica con API Key.
- Documentación de errores básica.