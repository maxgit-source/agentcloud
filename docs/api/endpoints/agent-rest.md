# Módulo API REST: `/api/v1/agent` - Especificación Extensiva

## 1. Propósito del Módulo

### 1.1 Propósito General

El módulo de API REST de AgentCloud expõe una interfaz HTTP simple y bien definida para consumir las capacidades cognitivas del agente sin acoplar al cliente al contrato interno gRPC. Este módulo actúa como la única puerta de entrada para frontends, herramientas internas, orquestadores externos y cualquier consumidor que requiera interacts con el sistema.

El diseño sigue el principio de **simplificación de interfaz**: mientras que internamente el sistema utiliza gRPC con Protocol Buffers para comunicación entre componentes, el cliente externo interactúa mediante JSON sobre HTTP, un estándar universal que no requiere conocimiento de la complejidad interna.

### 1.2 Responsabilidades del Módulo

El REST Gateway tiene las siguientes responsabilidades claramente definidas:

**Recepción y Validación de Requests**
- Recibir solicitudes HTTP bien formateadas.
- Validar estructura del payload contra schemas definidos.
- Validar contenido semántico según reglas de negocio.
- Verificar autenticación y autorización.

**Traducción de Protocolos**
- Convertir JSON (HTTP) a mensajes Protocol Buffers (gRPC).
- Mapear headers HTTP a metadata gRPC.
- Invertir la traducción para respuestas.

**Manejo de Errores**
- Detectar errores lo más tempranamente posible.
- Mapear errores de negocio a códigos HTTP apropiados.
- Adjuntar trace_id para trazabilidad.

**Funcionalidades Transversales**
- Rate limiting por tier de servicio.
- Logging estructurado de requests.
- Métricas de uso y rendimiento.
- health check del servicio.

### 1.3 Lo que el Módulo NO Debe Hacer

Para mantener separación de responsabilidades claras, el REST Gateway específicamente no debe:

- Ejecutar lógica de procesamiento de IA directamente.
- Conocer detalles de implementación del agente Python.
- Persistir conversaciones o estados de sesión (delega al agente Python).
- Realizar llamadas directas a modelos de Gemini (delega al agente).
- Gestionar conexiones de base de datos (delega al agente).

### 1.4 Relación con Componentes Externos

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     CONSUMIDORES EXTERNOS                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
│  │ Frontend │  │  Tools   │  │Webhookers│  │ CI/CD    │               │
│  │   Web    │  │   CLI    │  │         │  │ Systems  │               │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘               │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ HTTP/1.1 o HTTP/2
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     REST GATEWAY (Java/Spring)                          │
│  ┌───────────────────────────────────────��──────────────────────────┐   │
│  │                    AgentController                               │   │
│  │   • Endpoints REST (/api/v1/agent/*)                            │   │
│  │   • Validación de schemas                                       │   │
│  │   • Autenticación                                              │   │
│  │   • Mapeo de errores                                          │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                     │                                    │
│                                     ▼                                    │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    AgentService                                 │   │
│  │   • Traducción DTO → Protobuf                                 │   │
│  │   • Reintentos                                                │   │
│  │   • Métricas                                                  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                     │                                    │
│                                     ▼                                    │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    gRPC Client                                 │   │
│  │   • Stub hacia Python                                         │   │
│  │   • Serialización                                            │   │
│  │   • Timeout y Backoff                                         │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │ gRPC
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     gRPC SERVER (Python)                                │
│  (Fuera del alcance de este documento)                                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Endpoints

### 2.1 Chat Conversacional

#### 2.1.1 Propósito y Descripción

El endpoint de chat conversacional (`POST /api/v1/agent/chat`) proporciona una interfaz para interacción multi-turno con el agente. Este endpoint mantiene contexto de sesión a través de múltiples intercambios, permitiendo conversaciones coherentes donde el usuario puede construir sobre lo dicho anteriormente.

El caso de uso principal es crear un asistente conversacional que:
- Recuerde el contexto de la conversación.
- Mantenga estado entre múltiples requests.
- Proporcione respuestas contextualmente relevantes.

#### 2.1.2 Cuándo Usar Este Endpoint

**Casos de uso apropiados**:
- Chat de soporte técnico interactivo.
- Asistente de arquitectura de software.
- Pre-review de código donde el usuario pega código y recibe feedback.
- Conversación informativa multi-turno.
- Resolución de problemas técnica con contexto acumulado.

**Casos donde NO usar**:
- procesamiento de documentos individuales (usar `/text`).
- Análisis de imágenes (usar `/image`).
- Tareas automatizadas con contexto estructurado (usar `/task`).
- procesamiento batch (no soportado en v1).

#### 2.1.3 Autenticación y Autorización

| Aspecto | Estado | Notas |
|---------|--------|-------|
| API Key | Recomendado | `X-API-Key` header |
| JWT | Objetivo | `Authorization: Bearer` |
| OAuth2 | Futuro | No implementado |

**Scopes requeridos**:

| Scope | Descripción |
|-------|-------------|
| `agent:chat` | Permitido para chat |
| `agent:admin` | Incluye chat |

#### 2.1.4 Request

**HTTP Method**: `POST`

**URL**: `/api/v1/agent/chat`

**Headers**:

| Header | Obligatorio | Valor |
|--------|------------|-------|
| `Content-Type` | Sí | `application/json` |
| `Authorization` | Recomendado | `Bearer <token>` o `X-API-Key: <key>` |
| `X-Trace-ID` | Recomendado | UUID para trazabilidad |

**Body JSON**:

```json
{
  "prompt": " string (1-8000 chars) ",
  "sessionId": " string (1-128 chars, opcional) ",
  "conversationId": " string (opcional) ",
  "context": " object (opcional) "
}
```

**Definición de Campos**:

| Campo | Tipo | Obligatoriedad | Validaciones |
|------|------|---------------|--------------|
| `prompt` | string | **Sí** | Mínimo 1 carácter, máximo 8000 caracteres. No空. |
| `sessionId` | string | No | Patrón: `^[a-zA-Z0-9-_]{1,128}$`. Si no se provee, se genera uno nuevo. |
| `conversationId` | string | No | UUID v4 o identificador estable. Si no se provee, se crea una nueva conversación. |
| `context` | object | No | Pares clave-valor para contexto adicional. Máximo 50 keys. |

**Ejemplo de Request**:

```bash
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -H "X-Trace-ID: abc-123-def" \
  -d '{
    "prompt": "Cómo implementaría un cache LRU en Python?",
    "sessionId": "session-abc123",
    "conversationId": "conv-xyz789"
  }'
```

#### 2.1.5 Response

**Respuesta Exitosa (HTTP 200)**:

```json
{
  "result": " string ",
  "success": true,
  "error": "",
  "metadata": {
    "conversationId": " conv-xyz789 ",
    "model": "gemini-pro",
    "tokensUsed": 150
  }
}
```

**Definición de Campos de Respuesta**:

| Campo | Tipo | Descripción |
|------|------|-------------|
| `result` | string | Respuesta generada por el agente |
| `success` | boolean | Indica si la operación fue exitosa |
| `error` | string | Mensaje de error (vacío si success=true) |
| `metadata` | object | Metadatos adicionales |

**Metadatos de Respuesta**:

| Campo | Tipo | Descripción |
|------|------|-------------|
| `conversationId` | string | ID de la conversación |
| `model` | string | Modelo utilizado |
| `tokensUsed` | integer | Tokens consumidos |

#### 2.1.6 Códigos de Error

| Código HTTP | Código Error | Descripción | Causa Común |
|------------|---------------|-------------|-------------|
| 400 | AGENT_VALIDATION_ERROR | Validación fallida | prompt vacío o excede límite |
| 401 | AGENT_UNAUTHORIZED | Autenticación faltante/inválida | Token faltante o inválido |
| 403 | AGENT_FORBIDDEN | Permisos insuficientes | Scope insuficiente |
| 422 | AGENT_MODEL_ERROR | Error del modelo | Modelo no disponible |
| 429 | AGENT_RATE_LIMITED | Rate limit excedido | Demasiadas solicitudes |
| 500 | AGENT_INTERNAL_ERROR | Error interno | Error inesperado |
| 502 | AGENT_UPSTREAM_UNAVAILABLE | gRPC no disponible | Python agente caído |
| 503 | AGENT_UNAVAILABLE | Servicio no disponible | Mantenimiento |
| 504 | AGENT_UPSTREAM_TIMEOUT | Timeout | gRPC timeout |

**Ejemplo de Error (HTTP 400)**:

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
    "trace_id": "abc-123-def"
  }
}
```

#### 2.1.7 Efectos Secundarios

**Efectos directamente observables**:
- Se crea un registro de conversación en la base de datos (si es nueva).
- Se almacenan el prompt y la respuesta en el historial.
- Se actualiza `last_accessed_at` de la sesión.

**Efectos en sistemas externos**:
- Llamada al modelo Gemini para generar respuesta.
- Persistencia en PostgreSQL.

#### 2.1.8 Idempotencia

**Este endpoint NO es idempotente**. Múltiples llamadas con el mismo prompt pueden producir diferentes respuestas debido a la naturaleza del modelo de lenguaje.

**Recomendaciones paraClientes**:
- No reintentar automáticamente en errores 5xx.
- Usar el mismo `sessionId` y `conversationId` para mantener contexto.
- Implementar retry logic con exponential backoff si hay errores de red.

#### 2.1.9 Casos Límite

| Caso Límite | Comportamiento | Recomendación |
|------------|---------------|----------------|
| prompt vacío | Retorna 400 | Validar antes de enviar |
| prompt > 8000 chars | Retorna 400 | Truncar o dividir |
| sessionId muy largo | Retorna 400 | Usar máx 128 caracteres |
| conversationId inexistente | Crea nueva | No es error |
| gRPC caído | Retorna 502 | Reintentar después |
| Gemini timeout | Retorna 504 | Reintentar después |
| DB caído | Retorna 500 | Reintentar después |

#### 2.1.10 Ejemplos Completos

**Ejemplo 1: Chat básico**:

```bash
# Request
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{"prompt": "Hola, cómo estás?"}'

# Response (200 OK)
{
  "result": "¡Hola! Estoy bien, gracias por preguntar. ¿En qué puedo ayudarte hoy?",
  "success": true,
  "error": "",
  "metadata": {
    "conversationId": "550e8400-e29b-41d4-a716-446655440000",
    "model": "gemini-pro",
    "tokensUsed": 45
  }
}
```

**Ejemplo 2: Chat con contexto previo (continuación)**:

```bash
# Request (continuando conversación previa)
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -d '{
    "prompt": "Gracias! Ahora dime cómo lo harías en Rust?",
    "sessionId": "session-abc123",
    "conversationId": "conv-xyz789"
  }'

# Response (200 OK)
{
  "result": "En Rust, puedes implementar un cache LRU usando un HashMap para acceso O(1) y una lista enlazada doubly para mantener el orden. Aquí tienes un ejemplo básico...",
  "success": true,
  "error": "",
  "metadata": {
    "conversationId": "conv-xyz789",
    "model": "gemini-pro",
    "tokensUsed": 280
  }
}
```

**Ejemplo 3: Error de validación**:

```bash
# Request (prompt vacío)
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{"prompt": ""}'

# Response (400 Bad Request)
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
    "trace_id": "def-456-ghi"
  }
}
```

---

### 2.2 Procesamiento de Texto

#### 2.2.1 Propósito y Descripción

El endpoint de procesamiento de texto (`POST /api/v1/agent/text`) proporciona capacidades de transformación textual sin el overhead de会话 semántica. A diferencia del chat, este endpoint está diseñado para operaciones puntuales de procesamiento de texto donde no se requiere mantener historial.

Las operaciones incluyen:
- **Resumen**: Extraer los puntos principales de un texto largo.
- **Extracción**: Identificar y extraer información estructurada.
- **Generación**: Generar contenido basado en plantillas.
- **Reformulación**: Reescribir o limpiar texto existente.

#### 2.2.2 Cuándo Usar Este Endpoint

**Casos de uso apropiados**:
- Resumir artículos o documentos largos.
- Extraer entidades (fechas, nombres, ubicaciones) de texto.
- Generar descripciones de productos.
- Limpiar y formatear texto.
- Traducir o reformular contenido.

**Casos donde NO usar**:
- Conversación interactiva (usar `/chat`).
- Análisis de imágenes (usar `/image`).
- Tareas con contexto estructurado (usar `/task`).

#### 2.2.3 Autenticación y Autorización

| Aspecto | Estado | Notas |
|---------|--------|-------|
| API Key | Recomendado | `X-API-Key` header |
| JWT | Objetivo | `Authorization: Bearer` |

**Scopes requeridos**:

| Scope | Descripción |
|-------|-------------|
| `agent:text` | Permitido para text |
| `agent:admin` | Incluye text |

#### 2.2.4 Request

**HTTP Method**: `POST`

**URL**: `/api/v1/agent/text`

**Headers**:

| Header | Obligatorio | Valor |
|--------|------------|-------|
| `Content-Type` | Sí | `application/json` |
| `Authorization` | Recomendado | `Bearer <token>` o `X-API-Key: <key>` |
| `X-Trace-ID` | Recomendado | UUID |

**Body JSON**:

```json
{
  "prompt": " string (1-10000 chars) ",
  "operation": " string (enum) ",
  "parameters": " object (opcional) "
}
```

**Definición de Campos**:

| Campo | Tipo | Obligatoriedad | Validaciones |
|------|------|---------------|--------------|
| `prompt` | string | **Sí** | Mínimo 1 carácter, máximo 10000 caracteres |
| `operation` | string | **Sí** | Enum: `summarize`, `extract`, `generate`, `reformulate` |
| `parameters` | object | No | Parámetros específicos por operación |

**Parámetros por Operación**:

| Operación | Parámetros | Descripción |
|-----------|-------------|-------------|
| `summarize` | `maxLength` (int, opcional) | Longitud máxima del resumen |
| `extract` | `schema` (object, opcional) | Schema de extracción |
| `generate` | `template` (string) | Plantilla de generación |
| `reformulate` | `style` (string, opcional) | Estilo: `formal`, `informal`, `technical` |

**Ejemplo de Request**:

```bash
curl -X POST https://api.agentcloud.ai/api/v1/agent/text \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{
    "prompt": "El proyecto Argus es una iniciativa de código abierto que busca democratizar el acceso a herramientas de inteligencia artificial. Fue iniciaron en 2023 por un equipo de ingenieros de Google y ahora cuenta con más de 5000 contribuyentes.",
    "operation": "summarize",
    "parameters": {
      "maxLength": 50
    }
  }'
```

#### 2.2.5 Response

**Respuesta Exitosa (HTTP 200)**:

```json
{
  "result": " string ",
  "success": true,
  "error": "",
  "metadata": {
    "operation": "summarize",
    "model": "gemini-pro",
    "tokensUsed": 120
  }
}
```

#### 2.2.6 Códigos de Error

| Código HTTP | Código Error | Descripción |
|------------|---------------|-------------|
| 400 | AGENT_VALIDATION_ERROR | Validación fallida |
| 401 | AGENT_UNAUTHORIZED | Autenticación faltante |
| 403 | AGENT_FORBIDDEN | Scope insuficiente |
| 422 | AGENT_OPERATION_ERROR | Operación no válida |
| 429 | AGENT_RATE_LIMITED | Rate limit excedido |
| 500 | AGENT_INTERNAL_ERROR | Error interno |
| 504 | AGENT_UPSTREAM_TIMEOUT | Timeout |

#### 2.2.7 Efectos Secundarios

- Persistencia del request en logs de auditoría.
- Llamada al modelo Gemini.

#### 2.2.8 Ejemplos Completos

**Ejemplo 1: Resumen**:

```bash
# Request
curl -X POST https://api.agentcloud.ai/api/v1/agent/text \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{
    "prompt": "El proyecto Argus es una iniciativa de código abierto que busca democratizar el acceso a herramientas de inteligencia artificial. Fue iniciaron en 2023 por un equipo de ingenieros de Google y ahora cuenta con más de 5000 contribuyentes.",
    "operation": "summarize",
    "parameters": {
      "maxLength": 50
    }
  }'

# Response
{
  "result": "Argus es una iniciativa open-source iniciada en 2023 por ex-ingenieros de Google para democratizar herramientas de IA, con más de 5000 contribuyentes.",
  "success": true,
  "error": "",
  "metadata": {
    "operation": "summarize",
    "model": "gemini-pro",
    "tokensUsed": 85
  }
}
```

**Ejemplo 2: Extracción**:

```bash
# Request
curl -X POST https://api.agentcloud.ai/api/v1/agent/text \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{
    "prompt": "La reunión está programada para el 15 de enero de 2024 a las 10:00 AM en la oficina de Madrid. Juan García será el presenter.",
    "operation": "extract",
    "parameters": {
      "schema": {
        "type": "object",
        "properties": {
          "fecha": {"type": "string"},
          "hora": {"type": "string"},
          "ubicacion": {"type": "string"},
          "presenter": {"type": "string"}
        }
      }
    }
  }'

# Response
{
  "result": "{\"fecha\": \"15 de enero de 2024\", \"hora\": \"10:00 AM\", \"ubicacion\": \"Madrid\", \"presenter\": \"Juan García\"}",
  "success": true,
  "error": "",
  "metadata": {
    "operation": "extract",
    "model": "gemini-pro",
    "tokensUsed": 95
  }
}
```

---

### 2.3 Análisis de Imágenes

#### 2.3.1 Propósito y Descripción

El endpoint de análisis de imágenes (`POST /api/v1/agent/image`) permite analizar imágenes utilizando capacidades de visión por computadora. El sistema procesa la imagen указана y responde preguntas o genera descripciones basadas en el contenido visual.

Este endpoint es útil para:
- Análisis de screenshots de errores.
- Descripción de diagramas técnicos.
- Verificación visual contra especificaciones.
- Extracción de texto de imágenes (OCR básico).

#### 2.3.2 Cuándo Usar Este Endpoint

**Casos de uso apropiados**:
- Análisis de capturas de pantalla de errores.
- Descripción de diagrams o flujos.
- Verificación de layouts.
- Extracción de texto de imágenes.

**Casos donde NO usar**:
- Chat conversacional (usar `/chat`).
- procesamiento de texto (usar `/text`).
- Tareas automatizadas (usar `/task`).

#### 2.3.3 Autenticación y Autorización

**Scopes requeridos**:

| Scope | Descripción |
|-------|-------------|
| `agent:image` | Permitido para image |
| `agent:admin` | Incluye image |

#### 2.3.4 Request

**HTTP Method**: `POST`

**URL**: `/api/v1/agent/image`

**Headers**:

| Header | Obligatorio | Valor |
|--------|------------|-------|
| `Content-Type` | Sí | `application/json` |
| `Authorization` | Recomendado | `Bearer <token>` o `X-API-Key: <key>` |
| `X-Trace-ID` | Recomendado | UUID |

**Body JSON**:

```json
{
  "imageUrl": " string (URL) ",
  "imagePath": " string (ruta local) ",
  "prompt": " string (1-1000 chars) "
}
```

**Nota**: Solo uno de `imageUrl` o `imagePath` debe especificarse, no ambos.

**Definición de Campos**:

| Campo | Tipo | Obligatoriedad | Validaciones |
|------|------|---------------|--------------|
| `imageUrl` | string | Condicional* | URL válida publicly accesible |
| `imagePath` | string | Condicional* | Ruta válida en el contenedor |
| `prompt` | string | **Sí** | 1-1000 caracteres |

*Uno de `imageUrl` o `imagePath` es obligatorio.

**Ejemplo de Request**:

```bash
curl -X POST https://api.agentcloud.ai/api/v1/agent/image \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{
    "imageUrl": "https://example.com/screenshot.png",
    "prompt": "Describe los elementos visibles en esta captura de pantalla"
  }'
```

#### 2.3.5 Response

**Respuesta Exitosa (HTTP 200)**:

```json
{
  "result": " string ",
  "success": true,
  "error": "",
  "metadata": {
    "model": "gemini-pro-vision",
    "imageSize": "1920x1080",
    "tokensUsed": 180
  }
}
```

#### 2.3.6 Códigos de Error

| Código HTTP | Código Error | Descripción |
|------------|---------------|-------------|
| 400 | AGENT_VALIDATION_ERROR | Validación fallida |
| 401 | AGENT_UNAUTHORIZED | Autenticación fallida |
| 403 | AGENT_FORBIDDEN | Scope insuficiente |
| 404 | AGENT_IMAGE_NOT_FOUND | Imagen no encontrada |
| 413 | AGENT_IMAGE_TOO_LARGE | Imagen excede tamaño |
| 429 | AGENT_RATE_LIMITED | Rate limit |
| 500 | AGENT_INTERNAL_ERROR | Error interno |

#### 2.3.7 Casos Límite

| Caso Límite | Comportamiento |
|------------|---------------|
| Imagen no encontrada (URL) | Retorna 404 |
| Imagen no encontrada (path) | Retorna 404 |
| Imagen > 10MB | Retorna 413 |
| Formato no soportado | Retorna 400 |
| prompt vacío | Retorna 400 |

---

### 2.4 Ejecución de Tareas

#### 2.4.1 Propósito y Descripción

El endpoint de ejecución de tareas (`POST /api/v1/agent/task`) permite ejecutar tareas estructuradas con contexto personalizado. A diferencia del chat, este endpoint está diseñado para operaciones donde se proporciona un contexto estructurado de pares clave-valor.

Las tareas comunes incluyen:
- Generación de checklists de release.
- Planes de migración entre sistemas.
- Propuestas de diseño estructuradas.
- Análisis de impacto en contexto específico.

#### 2.4.2 Cuándo Usar Este Endpoint

**Casos de uso apropiados**:
- Generación de checklists de Release.
- Planes de migración.
- Análisis de impacto.
- Propuestas de diseño.

**Casos donde NO usar**:
- Chat conversacional (usar `/chat`).
- procesamiento de texto simple (usar `/text`).
- Análisis de imágenes (usar `/image`).

#### 2.4.3 Autenticación y Autorización

**Scopes requeridos**:

| Scope | Descripción |
|-------|-------------|
| `agent:task` | Permitido para task |
| `agent:admin` | Incluye task |

#### 2.4.4 Request

**HTTP Method**: `POST`

**URL**: `/api/v1/agent/task`

**Body JSON**:

```json
{
  "task": " string (1-500 chars) ",
  "context": {
    "key1": " value1 ",
    "key2": " value2 "
  }
}
```

**Definición de Campos**:

| Campo | Tipo | Obligatoriedad | Validaciones |
|------|------|---------------|--------------|
| `task` | string | **Sí** | 1-500 caracteres |
| `context` | object | No | Máximo 50 keys, cada key max 1000 chars |

**Ejemplo de Request**:

```bash
curl -X POST https://api.agentcloud.ai/api/v1/agent/task \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-test-123" \
  -d '{
    "task": "Generar checklist de release para aplicación basada en Spring Boot",
    "context": {
      "tecnologia": "Spring Boot 3.0",
      "base_datos": "PostgreSQL",
      "infraestructura": "AWS ECS",
      "integraciones": "Stripe, SendGrid"
    }
  }'
```

#### 2.4.5 Response

**Respuesta Exitosa (HTTP 200)**:

```json
{
  "result": " string (checklist estructurado) ",
  "success": true,
  "error": "",
  "metadata": {
    "task": "checklist_release",
    "model": "gemini-pro",
    "tokensUsed": 350
  }
}
```

#### 2.4.6 Códigos de Error

| Código HTTP | Código Error | Descripción |
|------------|---------------|-------------|
| 400 | AGENT_VALIDATION_ERROR | Validación fallida |
| 401 | AGENT_UNAUTHORIZED | Autenticación fallida |
| 403 | AGENT_FORBIDDEN | Scope insuficiente |
| 422 | AGENT_TASK_ERROR | Error en ejecución |
| 429 | AGENT_RATE_LIMITED | Rate limit |
| 500 | AGENT_INTERNAL_ERROR | Error interno |

---

### 2.5 Verificación de Salud

#### 2.5.1 Propósito y Descripción

El endpoint de verificación de salud (`GET /api/v1/agent/health`) proporciona información sobre el estado de salud del servicio. Este endpoint está diseñado para:

- Verificación de disponibilidad por load balancers.
- Monitoreo de infraestructura.
- health checks en contenedores.
- Verificación de dependencias upstream.

#### 2.5.2 Cuándo Usar Este Endpoint

**Casos de uso apropiados**:
- health checks para Kubernetes/ Docker.
- Verificación antes de requests.
- Monitoreo de disponibilidad.
- Load balancer checks.

#### 2.5.3 Request

**HTTP Method**: `GET`

**URL**: `/api/v1/agent/health`

**Headers**: No se requiere autenticación.

**Ejemplo**:

```bash
curl -X GET https://api.agentcloud.ai/api/v1/agent/health
```

#### 2.5.4 Response

**Respuesta Exitosa (HTTP 200)**:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "services": {
    "api": "healthy",
    "grpc": "healthy",
    "database": "healthy",
    "model": "healthy"
  }
}
```

**Definición de Campos**:

| Campo | Tipo | Descripción |
|------|------|-------------|
| `status` | string | Estado general: `healthy`, `degraded`, `unhealthy` |
| `version` | string | Versión de la API |
| `timestamp` | string | Timestamp ISO 8601 |
| `services` | object | Estado de servicios dependientes |

**Estados de Servicios**:

| Estado | Significado |
|--------|-------------|
| `healthy` | Servicio operando normalmente |
| `degraded` | Servicio operando con limitaciones |
| `unhealthy` | Servicio no disponible |

#### 2.5.5 Casos de Degradación

| Componente Caído | Estado Resultante |
|------------------|---------------------|
| gRPC Server | `api: degraded`, `grpc: unhealthy` |
| Database | `api: degraded`, `database: unhealthy` |
| Gemini API | `api: degraded`, `model: unhealthy` |

---

## 3. Validaciones y Reglas Comunes

### 3.1 Validaciones Transversales

Todos los endpoints comparten las siguientes validaciones:

| Validación | Regla | Código de Error |
|------------|-------|-----------------|
| Content-Type | Debe ser `application/json` | AGENT_INVALID_FORMAT |
| Payload size | Máximo 10MB | AGENT_TOO_LARGE |
| JSON parseable | Debe ser JSON válido | AGENT_INVALID_FORMAT |
| Trace-ID | Si se provee, debe ser UUID válido | AGENT_INVALID_FORMAT |

### 3.2 Rate Limiting

| Tier | Límite | Ventana |
|------|--------|---------|
| Free | 10 req/min | Minuto |
| Basic | 60 req/min | Minuto |
| Premium | 300 req/min | Minuto |
| Enterprise | Custom | Custom |

**Headers de Rate Limiting**:

| Header | Descripción |
|--------|-------------|
| `X-RateLimit-Limit` | Límite de requests |
| `X-RateLimit-Remaining` | Requests restantes |
| `X-RateLimit-Reset` | Timestamp de reset |

---

## 4. Criterios de Aceptación General

Para todos los endpoints, los siguientes criterios deben cumplirse:

### 4.1 Completitud de Documentación

- [ ] Cada endpoint tiene propósito documentado.
- [ ] Cada endpoint tiene casos de uso documentados.
- [ ] Request body completamente especificado.
- [ ] Response body completamente especificado.
- [ ] Códigos de error documentados.
- [ ] Ejemplos completos para cada caso.

### 4.2 Implementación

- [ ] Validación de esquemas implementada.
- [ ] Autenticación básica implementada.
- [ ] Manejo de errores estructurado.
- [ ] Trace ID propagado.
- [ ] logging estructurado.

### 4.3 Estado Objetivo vs Estado Actual

**Estado Actual**: 
- Validación parcial.
- Sin autenticación robusta.
- Errores genéricos.

**Estado Objetivo**:
- Validación completa con mensajes específicos.
- JWT authentication.
- Códigos HTTP correctos.

---

## 5. Notas de Consistencia

### 5.1 Diferencia entre diseño e implementación

La implementación actual presenta brechas respecto al diseño documentado:

| Aspecto | Diseño | Implementación |
|---------|--------|----------------|
| Autenticación | JWT | Ninguna |
| Códigos HTTP | 4xx/5xx específicos | 200 con success=false |
| Rate limiting | Por tier | Ninguno |
| Validation | Completa | Parcial |

### 5.2 Plan de Mitigación

**Inmediato** (Sprint actual):
- Completar validación de esquemas.
- Añadir mensajes de error específicos.

**Corto plazo** (1-2 sprints):
- Implementar JWT authentication.
- Implementar rate limiting básico.
- Corregir códigos HTTP.

**Medio plazo** (2-4 sprints):
- Circuit breaker.
- Métricas avanzadas.
- health checks profundos.

---

## 6. Referencias

- [Schemas](./schemas/request-response-models.md)
- [Errores](./errors/error-handling.md)
- [Autenticación](./authentication/auth-flow.md)
- [gRPC](./integrations/grpc-integration.md)