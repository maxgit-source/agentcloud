# Estrategia de Versionado y Evolución de API - Especificación Extensa

## 1. Principios de Versionado

### 1.1 Propósito

El versionado de API asegura que los cambios en la API no rompan clientes existentes mientras permiten evolución continua. Este documento establece la estrategia completa de versionado para REST y gRPC, balances entre estabilidad y evolución, y procedimientos de migración.

### 1.2 Principios Fundamentales

**Compatibilidad hacia atrás (Backward Compatibility)**
- Clientes existentes deben seguir funcionando sin cambios.
- Nuevas funcionalidades no deben romper existentes.
- Cambios additive son preferidos sobre breaking changes.

**Versionado explícito**
- Cada cambio significativo requiere versión.
- URL contener versión mayor.
- Cambios claros y documentados.

**Evolución aditiva**
- Añadir nuevos campos es bien.
- Quitar campos es breaking.
- Cambiar semántica es breaking.

**Deprecación graceful**
- deprecated features avisadas con anticipación.
- Periodo de gracia suficiente.
- Migración asistida.

---

## 2. Versionado REST

### 2.1 Estructura de URLs

**Formato**: `/api/v{major}/{resource}`

| Version | URL Base | Estado |
|---------|---------|--------|
| 1 | `/api/v1/agent/*` | ACTIVE |
| 2 | `/api/v2/agent/*` | PLANNED |

**Examples**:
```
GET /api/v1/agent/chat
POST /api/v1/agent/text
GET /api/v1/agent/health
```

### 2.2 Tipos de Cambios

| Tipo | Ejemplo | Versión | Acción |
|------|---------|---------|--------|
| Compatible | Nuevo endpoint | Mismo | No necesita versión |
| Compatible | Nuevo campo opcional | Mismo | Añadir sin versión |
| Compatible | Nuevo valor enum | Mismo | Añadir sin versión |
| Compatible | Nuevo código de error | Mismo | Añadir sin versión |
| Incompatible | Eliminar campo | Nueva mayor | Nueva versión |
| Incompatible | Cambiar tipo | Nueva mayor | Nueva versión |
| Incompatible | Cambiar semántica | Nueva mayor | Nueva versión |
| Incompatible | Eliminar endpoint | Nueva mayor | Nueva versión |
| Incompatible | Cambiar formato | Nueva mayor | Nueva versión |

### 2.3 Ejemplos de Compatibilidad

**Añadir campo opcional (Compatible)**:

```
v1 Response:
{
  "result": "...",
  "success": true
}

v1 Response (actualizada):
{
  "result": "...",
  "success": true,
  "metadata": {}  // Nuevo campo opcional
}
```

**Añadir endpoint (Compatible)**:

```
# Disponible en v1 sin cambio
POST /api/v1/agent/image
```

**Cambiar tipo (Incompatible)**:

```
# v1
"error": "string"

# v2 (breaking)
"errors": [{"code": "...", "message": "..."}]
```

### 2.4 Headers de Versionado

| Header | Ejemplo | Uso |
|--------|----------|-------|
| `Accept` | `application/json; version=1` | Versión preferida |
| `Accept-Version` | `1`, `2` | Versión mayor |
| `X-API-Version` | `1.0.0` | Versión exacta |

---

## 3. Versionado gRPC

### 3.1 Evolución de Protocol Buffers

**Reglas de Evolución**:

1. **Nunca cambiar números de tags**: Una vez asignado, el tag es permanente.
2. **Nunca reutilizar tags**: Tags eliminados = gone forever.
3. **Usar campos opcionales**: `optional` keyword.
4. **Añadir nuevos campos**: Siempre allowed.

**Syntax**:

```protobuf
// OK: Añadir nuevo campo
message ChatRequest {
  string prompt = 1;
  // Nuevo campo (compatible)
  optional string session_id = 3;
  // ERROR: Cambiar tipo de prompt de string a int
  // message ChatRequest {
  //   int32 prompt = 1;  // BREAKING!
  // }
}
```

### 3.2 Paquetes

```
package agentcloud.gemini.v1;
package agentcloud.gemini.v2;  // Nueva versión
```

### 3.3 Servicios

```protobuf
// v1
service GeminiAgentService {
  rpc Chat(ChatRequest) returns (ChatResponse);
}

// v2 (nuevo servicio, mantener v1 para backward)
service GeminiAgentServiceV2 {
  rpc Chat(ChatRequestV2) returns (ChatResponseV2);
  rpc StreamChat(StreamChatRequest) returns (stream ChatResponse);
}
```

### 3.4 Reserved Fields

**Protección contra reuse accidental**:

```protobuf
message ChatRequest {
  reserved 10, 20 to 30;  // Tags no disponibles
  reserved "deprecated_field";  // Nombres no disponibles
  
  string prompt = 1;
  optional string session_id = 2;
}
```

---

## 4. Estrategia de Transición

### 4.1 Fases de Release

```
┌─────────────────────────────────────────────────────────────────┐
│                 CICLO DE RELEASE                      │
└─────────────────────────────────┘

┌──────────────┐
│  Planning    │ ← Definir cambios, categorizar
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Development │ ← Implementar, tests
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Beta       │ ← Released con feature flag
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  General    │ ← Released generalmente
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Deprecated │ ← Avisar, dar tiempo
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Removed    │ ← Eliminar
└──────────────┘
```

### 4.2 Feature Flags

**Para cambios gradual**:

```json
{
  "features": {
    "new_chat_format": {
      "enabled": true,
      "percentage": 10
    }
  }
}
```

**Header para testing**:

```
X-Feature-Flag: new_chat_format=true
```

### 4.3 Deprecation Policy

**Timeline**:

| Fase | Duración | Acción |
|------|----------|--------|
| Announce | 30 días | Avisar en documentación |
| Deprecated | 90 días |仍 funciona, warnings |
| End of Life | 180 días | Eliminar |

**Comunicación**:

1. **Release notes**: Documentar deprecation.
2. **Headers deprecation**: `Deprecation: true`.
3. **Warning response**: Incluir en metadata.

---

## 5. Migración guide

### 5.1 Migración de v1 a v2

**Pasos para clientes**:

```
1. Revisar breaking changes
   └── Leer migration guide
   
2. Actualizar código
   └── Usar nuevos endpoints/formatos
   
3. Testear en staging
   └── Verificar funcionalidad
   
4. Deployar
   └── Cambiar a v2 URL
   
5. Monitorear
   └── Verificar métricas
```

### 5.2 Breaking Changes Típicos

| Cambio | v1 | v2 | Acción |
|--------|-----|-----|--------|
| Campo eliminado | `sessionId` | ✗ | Usar `session_id` |
| Tipo cambiado | `error: string` | `error: object` | Adaptar tipo |
| Endpoint movido | POST /chat | POST /v2/chat | Cambiar URL |
| Campo renombrado | `success` | `succeeded` | Usar nuevo nombre |

---

## 6. Versionado de Esquemas

### 6.1 Schema Versioning

**Formato**: `{resource}.v{major}.json`

```
schemas/
├── chat.v1.json
├── chat.v2.json
├── text.v1.json
└── text.v2.json
```

### 6.2 JSON Schema con Version

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "ChatRequest",
  "version": "1.0.0",
  "type": "object",
  "properties": {
    "prompt": {
      "type": "string",
      "minLength": 1,
      "maxLength": 8000
    }
  }
}
```

---

## 7. Códigos de Error de Versionado

| Código | HTTP | Descripción |
|--------|------|-------------|
| AGENT_VERSION_NOT_SUPPORTED | 400 | Versión no soportada |
| AGENT_VERSION_REQUIRED | 400 | Versión requerida |
| AGENT_DEPRECATED | 410 | Recurso deprecated |

### 7.1 Ejemplo: Versión No Soportada

```json
{
  "error": {
    "code": "AGENT_VERSION_NOT_SUPPORTED",
    "message": "La versión 3 de API no está disponible. Versiones disponibles: 1, 2",
    "details": [],
    "trace_id": "abc-123-def"
  }
}
```

### 7.2 Ejemplo: Recurso Deprecated

```json
{
  "error": {
    "code": "AGENT_DEPRECATED",
    "message": "Este endpoint será eliminado en v3. Por favor migre a /api/v2/agent/chat",
    "details": [],
    "trace_id": "abc-123-def"
  },
  "headers": {
    "Deprecation": "true",
    "Link": "</api/v2/agent/chat>; rel=\"successor-version\""
  }
}
```

---

## 8. Best Practices

### 8.1 Para Proveedores

1. **Documentar cada cambio**.
2. **Comunicar deprecation temprano**.
3. **Mantener backward compatibility**.
4. **Proveer migration guides**.
5. **Soportar versión anterior durante transición**.

### 8.2 Para Clientes

1. **No hardcodear URLs**.
2. **Handlearning responses**.
3. **Usar version headers**.
4. **Monitorear deprecation notices**.
5. **Mantener compatibility layer**.

### 8.3 Versionado Semántico

**Formato**: `MAJOR.MINOR.PATCH`

| Componente | Cambio | Ejemplo |
|------------|--------|---------|
| MAJOR | Breaking changes | 1.0.0 → 2.0.0 |
| MINOR | Nuevas features (compatible) | 1.0.0 → 1.1.0 |
| PATCH | Bug fixes | 1.0.0 → 1.0.1 |

---

## 9. Herramientas de Soporte

### 9.1 OpenAPI Specification

```yaml
openapi: 3.0.3
info:
  title: AgentCloud API
  version: 1.0.0
  contact:
    name: API Support
    email: support@agentcloud.ai
```

### 9.2 API Blueprint

```markdown
FORMAT: 1A

# AgentCloud API

## GET /api/v1/agent/chat
+ Response 200 (application/json)
    + Attributes
        - result (string)
        - success (boolean)
```

---

## 10. Estado Actual vs Planeado

### 10.1 Estado Actual

- Versionado básico en URL.
- Sin cambios breaking yet.
- Documentación limitada.

### 10.2 Estado Planeado

**Corto plazo**:
- OpenAPI spec completa.
- Deprecation policy implementada.
- Migration guides.

**Medio plazo**:
- Versionado de esquemas.
- Feature flags.
- API versioning header.

---

## 11. Referencias

- [Endpoints](./endpoints/agent-rest.md)
- [Schemas](./schemas/request-response-models.md)
- [Errores](./errors/error-handling.md)