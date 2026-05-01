# Modelos de Request y Response - Especificación Extensa

## 1. Introducción a los Modelos de Datos

### 1.1 Propósito

Este documento establece la especificación completa de todos los modelos de datos utilizados en la API de AgentCloud, tanto en la capa REST (HTTP/JSON) como en la capa gRPC (Protocol Buffers). Los modelos definen los contratos de datos entre clientes y servicios, asegurando interoperabilidad y evolución controlada.

Cada modelo incluye:
- Definición de campos con tipos.
- Reglas de validación.
- Ejemplos de uso.
- Notas de evolución.

### 1.2 Convenciones de Nomenclatura

| Aspecto | Convención | Ejemplo |
|---------|------------|---------|
| JSON (REST) | snake_case | `conversation_id` |
| Protobuf (gRPC) | CamelCase | `conversationId` |
| URLs | kebab-case | `/api/v1/agent/chat` |
| Enum values | UPPER_SNAKE_CASE | `OPERATION_SUMMARIZE` |

### 1.3 Versionado de Modelos

Los modelos siguen el versionado de la API:
- Versión mayor en URL: `/api/v1/`
- Cambios backward-compatible no requieren versión.
- Cambios breaking requieren nueva versión mayor.

---

## 2. Modelos de Chat

### 2.1 ChatRequest (REST)

```json
{
  "prompt": " string (1-8000 chars) [OBLIGATORIO]",
  "sessionId": " string (1-128 chars, opcional)",
  "conversationId": " string (UUID, opcional)",
  "context": " object (opcional)"
}
```

#### Definición de Campos

| Campo | Tipo | Obligatoriedad | Validaciones | Descripción |
|------|------|---------------|--------------|-------------|
| `prompt` | string | **Obligatorio** | 1-8000 caracteres, no vacío | El mensaje del usuario |
| `sessionId` | string | Opcional | Patrón: `^[a-zA-Z0-9-_]{1,128}$` | Identificador de sesión |
| `conversationId` | string | Opcional | UUID v4 válido | Identificador de conversación |
| `context` | object | Opcional | Máximo 50 keys | Contexto adicional |

#### Reglas de Validación

1. **prompt**:
   - No puede estar vacío.
   - No puede ser solo espacios en blanco.
   - Máximo 8000 caracteres.
   - No puede contener caracteres de control (excepto saltos de línea).

2. **sessionId**:
   - Si se provee, debe cumplir el patrón alfanumérico + guiones.
   - Si no se provee, el servidor genera uno nuevo.

3. **conversationId**:
   - Si se provee, debe ser UUID v4 válido.
   - Si no se provee, se crea una nueva conversación.
   - Si el ID no existe, se crea uno nuevo.

4. **context**:
   - Máximo 50 pares clave-valor.
   - Cada key máximo 100 caracteres.
   - Cada value máximo 1000 caracteres.

#### Ejemplo

```json
{
  "prompt": "Cómo implementaría un cache LRU en Python?",
  "sessionId": "session-user-123",
  "conversationId": "550e8400-e29b-41d4-a716-446655440000",
  "context": {
    "lenguaje": "Python",
    "version": "3.11",
    "tipo_cache": "memoria"
  }
}
```

### 2.2 ChatResponse (REST)

```json
{
  "result": " string ",
  "success": " boolean ",
  "error": " string ",
  "metadata": {
    "conversationId": " string (UUID)",
    "model": " string ",
    "tokensUsed": " integer "
  }
}
```

#### Definición de Campos

| Campo | Tipo | Descripción |
|------|------|-------------|
| `result` | string | Respuesta generada por el agente |
| `success` | boolean | Indica éxito de la operación |
| `error` | string | Mensaje de error (vacío si success=true) |
| `metadata` | object | Metadatos adicionales |

#### Metadatos de ChatResponse

| Campo | Tipo | Descripción |
|------|------|-------------|
| `conversationId` | string | ID de la conversación |
| `model` | string | Modelo utilizado (e.g., "gemini-pro") |
| `tokensUsed` | integer | Tokens consumidos |

#### Ejemplo

```json
{
  "result": "Para implementar un cache LRU en Python, puedes usar collections.OrderedDict...",
  "success": true,
  "error": "",
  "metadata": {
    "conversationId": "550e8400-e29b-41d4-a716-446655440000",
    "model": "gemini-pro",
    "tokensUsed": 150
  }
}
```

---

## 3. Modelos de Texto

### 3.1 TextRequest (REST)

```json
{
  "prompt": " string (1-10000 chars) [OBLIGATORIO]",
  "operation": " string [OBLIGATORIO] ",
  "parameters": " object (opcional)"
}
```

#### Operaciones Válidas

| Operación | Descripción | Parámetros |
|-----------|-------------|------------|
| `summarize` | Resumir texto | `maxLength`, `style` |
| `extract` | Extraer información | `schema` |
| `generate` | Generar contenido | `template`, `input` |
| `reformulate` | Reformular texto | `style` |

#### Parámetros por Operación

**summarize**:

| Parámetro | Tipo |默认值 | Descripción |
|----------|------|---------|-------------|
| `maxLength` | integer | 100 | Máxima longitud del resumen |
| `style` | string | "bullet" | Estilo: "bullet", "paragraph", "heading" |

**extract**:

| Parámetro | Tipo | Descripción |
|------|------|-------------|
| `schema` | object | Schema JSON de extracción |

**generate**:

| Parámetro | Tipo | Descripción |
|------|------|-------------|
| `template` | string | Plantilla |
| `input` | object | Datos de entrada |

**reformulate**:

| Parámetro | Tipo |默认值 | Descripción |
|----------|------|---------|-------------|
| `style` | string | "formal" | Estilo: "formal", "informal", "technical" |

#### Ejemplo

```json
{
  "prompt": "El proyecto Argus es una iniciativa de código abierto...",
  "operation": "summarize",
  "parameters": {
    "maxLength": 50,
    "style": "bullet"
  }
}
```

### 3.2 TextResponse (REST)

```json
{
  "result": " string ",
  "success": " boolean ",
  "error": " string ",
  "metadata": {
    "operation": " string ",
    "model": " string ",
    "tokensUsed": " integer "
  }
}
```

#### Ejemplo

```json
{
  "result": "• Iniciativa open-source\n• Democratizar IA\n• +5000 contribuyentes",
  "success": true,
  "error": "",
  "metadata": {
    "operation": "summarize",
    "model": "gemini-pro",
    "tokensUsed": 85
  }
}
```

---

## 4. Modelos de Imagen

### 4.1 ImageRequest (REST)

```json
{
  "imageUrl": " string (URL, opcional)",
  "imagePath": " string (ruta local, opcional)",
  "prompt": " string (1-1000 chars) [OBLIGATORIO]"
}
```

**Nota**: Exactamente uno de `imageUrl` o `imagePath` debe especificarse.

#### Validaciones

| Campo | Obligatoriedad | Validaciones |
|------|---------------|--------------|
| `imageUrl` | Condicional | URL válida públicamente accesible |
| `imagePath` | Condicional | Ruta válida en contenedor |
| `prompt` | Obligatorio | 1-1000 caracteres |

#### Restricciones de Imagen

| Restricción | Valor |
|------------|-------|
| Máximo tamaño | 10 MB |
| Formatos soportados | PNG, JPG, JPEG, WEBP, GIF |
| Dimensión máxima | 4096x4096 pixels |

#### Ejemplo

```json
{
  "imageUrl": "https://example.com/screenshot.png",
  "prompt": "Describe los elementos visibles"
}
```

### 4.2 ImageResponse (REST)

```json
{
  "result": " string ",
  "success": " boolean ",
  "error": " string ",
  "metadata": {
    "model": " string ",
    "imageSize": " string ",
    "tokensUsed": " integer "
  }
}
```

---

## 5. Modelos de Tarea

### 5.1 TaskRequest (REST)

```json
{
  "task": " string (1-500 chars) [OBLIGATORIO]",
  "context": " object (opcional)"
}
```

#### Validaciones

| Campo | Obligatoriedad | Validaciones |
|------|---------------|--------------|
| `task` | Obligatorio | 1-500 caracteres |
| `context` | Opcional | Máximo 50 keys, 1000 chars cada value |

#### Ejemplo

```json
{
  "task": "Generar checklist de release",
  "context": {
    "tecnologia": "Spring Boot 3.0",
    "base_datos": "PostgreSQL",
    "infraestructura": "AWS"
  }
}
```

### 5.2 TaskResponse (REST)

```json
{
  "result": " string ",
  "success": " boolean ",
  "error": " string ",
  "metadata": {
    "task": " string ",
    "model": " string ",
    "tokensUsed": " integer "
  }
}
```

---

## 6. Modelos de Health

### 6.1 HealthResponse (REST)

```json
{
  "status": " string ",
  "version": " string ",
  "timestamp": " string (ISO 8601) ",
  "services": {
    "api": " string ",
    "grpc": " string ",
    "database": " string ",
    "model": " string "
  }
}
```

#### Estados

| Estado | Significado |
|--------|-------------|
| `healthy` | Operando normalmente |
| `degraded` | Operando con limitaciones |
| `unhealthy` | No disponible |

#### Ejemplo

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

---

## 7. Modelos de Error

### 7.1 ErrorResponse

```json
{
  "error": {
    "code": " string ",
    "message": " string ",
    "details": [
      {
        "field": " string ",
        "message": " string ",
        "type": " string "
      }
    ],
    "trace_id": " string "
  }
}
```

#### Campos de Error

| Campo | Tipo | Descripción |
|------|------|-------------|
| `code` | string | Código de error |
| `message` | string | Mensaje legible |
| `details` | array | Detalles específicos |
| `trace_id` | string | ID de trazabilidad |

#### Tipos de Detalles

| Tipo | Descripción |
|------|-------------|
| `required` | Campo obligatorio faltante |
| `invalid_type` | Tipo inválido |
| `pattern` | No cumple patrón |
| `max_length` | Excede longitud máxima |
| `min_length` | No alcanza longitud mínima |
| `enum` | Valor no válido |

#### Ejemplo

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

---

## 8. Modelos gRPC (Protocol Buffers)

### 8.1 ChatRequest (Protobuf)

```protobuf
message ChatRequest {
  string prompt = 1;
  string session_id = 2;
  string conversation_id = 3;
  map<string, string> metadata = 4;
}
```

### 8.2 ChatResponse (Protobuf)

```protobuf
message ChatResponse {
  string result = 1;
  bool success = 2;
  string error = 3;
  map<string, string> metadata = 4;
}
```

### 8.3 TextRequest (Protobuf)

```protobuf
message TextRequest {
  string prompt = 1;
  string operation = 2;
  map<string, string> parameters = 3;
}
```

### 8.4 ImageRequest (Protobuf)

```protobuf
message ImageRequest {
  string image_url = 1;
  string image_path = 2;
  string prompt = 3;
}
```

### 8.5 TaskRequest (Protobuf)

```protobuf
message TaskRequest {
  string task = 1;
  map<string, string> context = 2;
}
```

### 8.6 HealthCheckRequest/Response

```protobuf
message HealthCheckRequest {}

message HealthCheckResponse {
  string status = 1;
  string version = 2;
  map<string, string> services = 3;
}
```

### 8.7 Servicio gRPC

```protobuf
service GeminiAgentService {
  rpc Chat(ChatRequest) returns (ChatResponse);
  rpc ProcessText(TextRequest) returns (TextResponse);
  rpc AnalyzeImage(ImageRequest) returns (ImageResponse);
  rpc ExecuteTask(TaskRequest) returns (TaskResponse);
  rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse);
}
```

---

## 9. Modelos de Autenticación

### 9.1 ApiKeyRequest

```json
{
  "apiKey": " sk-... ",
  "expiresAt": " timestamp (opcional) "
}
```

### 9.2 TokenResponse

```json
{
  "accessToken": " string ",
  "tokenType": " string ",
  "expiresIn": " integer ",
  "refreshToken": " string (opcional) "
}
```

---

## 10. Modelos de Paginación (Futuro)

### 10.1 PageRequest

```json
{
  "page": 1,
  "size": 20,
  "sort": " created_at,desc "
}
```

### 10.2 PageResponse

```json
{
  "data": [],
  "page": 1,
  "size": 20,
  "totalElements": 100,
  "totalPages": 5
}
```

---

## 11. Convenciones de Serialización

### 11.1 JSON a Protobuf

| Tipo JSON | Tipo Protobuf | Notas |
|----------|-------------|-------|
| `string` | `string` | UTF-8 |
| `number` | `int32`/`int64` | Redondear |
| `boolean` | `bool` | |
| `array` | `repeated` | |
| `object` | `message` | |

### 11.2 Fechas

| Formato | Uso |
|--------|-----|
| ISO 8601 | JSON |
| `google.protobuf.Timestamp` | Protobuf |

### 11.3 Durations

| Formato | Uso |
|--------|-----|
| Segundos (integer) | JSON |
| `google.protobuf.Duration` | Protobuf |

---

## 12. Reglas de Evolución

### 12.1 Cambios Compatibles

- Añadir nuevo campo opcional.
- Añadir nuevo valor a enum.
- Añadir nuevo método.
- Cambiar nombre de campo (manteniendo el old como deprecated).

### 12.2 Cambios Incompatibles

- Eliminar campo.
- Cambiar tipo de campo.
- Cambiar nombre de campo sin deprecated.
- Eliminar valor de enum.
- Cambiar tipo de mensaje.

---

## 13. Referencias

- [Endpoints](./endpoints/agent-rest.md)
- [Errores](./errors/error-handling.md)
- [Autenticación](./authentication/auth-flow.md)