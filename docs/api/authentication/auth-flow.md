# Flujo de Autenticación - Especificación Extensa

## 1. Introducción a la Autenticación

### 1.1 Propósito

Este documento establece el sistema completo de autenticación y autorización de la API de AgentCloud. El propósito es asegurar que solo clientes autenticados y autorizados pueden acceder a los recursos, protegiendo tanto la privacidad de los usuarios como la integridad del sistema.

La autenticación en AgentCloud sigue las mejores prácticas de la industria:
- Tokenes JWT para autenticación stateless.
- Scopes para autorización granular.
- API Keys para acceso programático.
- Rate limiting por tier.

### 1.2 Objetivos de Seguridad

**Confidencialidad**
- Proteger datos de usuarios no autenticados.
- Evitar acceso no autorizado a conversaciones.
- Asegurar que solo el owner acceda a sus recursos.

**Integridad**
- Verificar identidad del cliente.
- Asegurar que las operaciones son autorizadas.
- Prevenir accesos cruzados entre usuarios.

**Disponibilidad**
- Prevenir ataques de fuerza bruta.
- Rate limiting por tier de servicio.
- Graceful degradation.

---

## 2. Métodos de Autenticación

### 2.1 API Key

**Propósito**: Autenticación simple para desarrollo y acceso programático básico.

**Uso**:
```bash
curl -H "X-API-Key: sk-xxxxx" https://api.agentcloud.ai/api/v1/agent/chat
```

**Características**:

| Aspecto | Detalle |
|---------|---------|
| Formato | `sk-` + 32 caracteres alfanuméricos |
| Ubicación | Header `X-API-Key` |
| Validación | Verificación directa contra base de datos |
| Expiración | Configurable por Key (default: 1 año) |
| Rate limit | Según tier |

**Ejemplo de Creación**:
```
sk-a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
```

**Ventajas**:
- Simple de usar.
- No requiere manejo de tokens.
- fácil de revocar.

**Desventajas**:
- Menos seguro que JWT.
- No soporta expiry automático.
- Menos granular para autorización.

**Casos de Uso**:
- Desarrollo y testing.
- Scripts de automatización.
- CI/CD pipelines.
- Backups de bajo volumen.

---

### 2.2 JWT (JSON Web Token)

**Propósito**: Autenticación robusta para producción con información de usuario y permisos.

**Uso**:
```bash
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c" https://api.agentcloud.ai/api/v1/agent/chat
```

**Estructura del JWT**:

El JWT consiste en tres partes separadas por puntos:

```
header.payload.signature
```

**Header**:
```json
{
  "alg": "RS256",
  "typ": "JWT"
}
```

**Payload**:
```json
{
  "sub": "user-123",
  "name": "John Doe",
  "email": "john@example.com",
  "scope": "agent:chat agent:text",
  "tenant_id": "tenant-abc",
  "iat": 1516239022,
  "exp": 1516242622
}
```

**Claims del Payload**:

| Claim | Tipo | Descripción | Obligatorio |
|-------|------|------------|------------|
| `sub` | string | Subject (user ID) | Sí |
| `name` | string | Nombre del usuario | No |
| `email` | string | Email del usuario | No |
| `scope` | string | Scopes separados por espacio | Sí |
| `tenant_id` | string | ID del tenant (multi-tenant) | No |
| `iat` | integer | Issued At (timestamp) | Sí |
| `exp` | integer | Expiration (timestamp) | Sí |
| `iss` | string | Issuer | Recomendado |
| `aud` | string | Audience | Recomendado |

**Firma**:

| Algoritmo | Uso | Seguridad |
|---------|-----|----------|
| HS256 | Symmetric (secret compartido) | Desarrollo |
| RS256 | Asymmetric (clave pública/privada) | Producción |
| ES256 | ECDSA | Producción |

**Ventajas**:
- Stateless (no requiere base de datos para validar).
- Información embebida (claims).
- Expiración automática.
- Firmas asimétricas disponibles.

---

### 2.3 OAuth2 (Futuro)

**Propósito**: Integración con proveedores de identidad externos.

**Flujo Planned**:
1. Cliente redirige a Authorization Server.
2. Usuario autentica con provider.
3. Authorization Server devuelve code.
4. Cliente exchange code por token.
5. Cliente usa token con API.

**Proveedores Soportados (Future)**:
- Google
- GitHub
- Microsoft

---

## 3. Scopes y Permisos

### 3.1 Definición de Scopes

Los scopes definen qué operaciones un token permite ejecutar.

**Estructura**: `resource:action`

| Scope | Recursos | Acciones |
|-------|----------|----------|
| `agent:chat` | /chat | Read, Write |
| `agent:text` | /text | Read, Write |
| `agent:image` | /image | Read, Write |
| `agent:task` | /task | Read, Write |
| `agent:admin` | Todos | Read, Write, Admin |

**Scopes Extendidos (Futuro)**:

| Scope | Descripción |
|-------|-------------|
| `agent:chat:write` | Solo escribir en chat |
| `agent:chat:read` | Solo leer conversaciones |
| `agent:admin:users` | Gestión de usuarios |
| `agent:admin:keys` | Gestión de API keys |
| `agent:admin:billing` | Gestión de billing |

### 3.2 Matriz de Permisos

| Endpoint | agent:chat | agent:text | agent:image | agent:task | agent:admin |
|----------|------------|-----------|------------|------------|-------------|
| POST /chat | ✓ | | | | ✓ |
| POST /text | | ✓ | | | ✓ |
| POST /image | | | ✓ | | ✓ |
| POST /task | | | | ✓ | ✓ |
| GET /health | ✓ | ✓ | ✓ | ✓ | ✓ |
| GET /admin/* | | | | | ✓ |

### 3.3 Validación de Scopes

**Middleware de Validación**:
```
Request → API Key/JWT → Extract Token → Validate Signature → Check Scopes → Check Expiry → Allow/Deny
```

**Lógica de Validación**:
1. Verificar token presente.
2. Verificar签名 (API Key o JWT).
3. Verificar expiración (exp claim).
4. Verificar issuer (iss claim).
5. Verificar audience (aud claim).
6. Verificar scopes para el endpoint.
7. Permitir o denegar.

---

## 4. Flujo Completo de Autenticación

### 4.1 Flujo de API Key

```
┌─────────────────────────────────────────────────────────────────────────────┐
│               FLUJO DE AUTENTICACIÓN CON API KEY               │
└────────────────────────────────────────────────────────────┘

1. Cliente tiene API Key
   │
   ▼
2. Envía request con X-API-Key header
   POST /api/v1/agent/chat
   X-API-Key: sk-abc123...
   │
   ▼
3. Gateway recibe request
   │
   ▼
4. Extraer API Key del header
   │
   ▼
5. Buscar key en base de datos
   │
   ├──► No encontrada → 401 AGENT_UNAUTHORIZED
   │
   ▼
6. Verificar estado de key
   │
   ├──► Inactiva → 401 AGENT_UNAUTHORIZED
   ├──► Expirada → 401 AGENT_TOKEN_EXPIRED
   │
   ▼
7. Verificar tier y limits
   │
   ├──► Rate limit excedido → 429 AGENT_RATE_LIMITED
   │
   ▼
8. Extract scopes de key
   │
   ▼
9. Verificar scope para endpoint
   │
   ├──► Scope insuficiente → 403 AGENT_FORBIDDEN
   │
   ▼
10. Autenticación exitosa
    │
    ▼
11. Propagar identidad al servicio
```

### 4.2 Flujo de JWT

```
┌─────────────────────────────────────────────────────────────────────────��───┐
│               FLUJO DE AUTENTICACIÓN CON JWT                     │
└────────────────────────────────────────────────────────────┘

1. Cliente tiene JWT
   │
   ▼
2. Envía request con Authorization header
   POST /api/v1/agent/chat
   Authorization: Bearer eyJ...
   │
   ▼
3. Gateway recibe request
   │
   ▼
4. Extraer JWT del header
   (remover "Bearer " prefix)
   │
   ▼
5. Decodificar JWT (base64url)
   │
   ├──► Inválido → 401 AGENT_INVALID_TOKEN
   │
   ▼
6. Verificar firma
   │
   ├──► HS256: comparar con secret
   ├──► RS256: verificar con pública
   │
   ├──► Inválida → 401 AGENT_INVALID_TOKEN
   │
   ▼
7. Verificar claims estándar
   │
   ├──► exp < now → 401 AGENT_TOKEN_EXPIRED
   ├──► iat > now → 401 AGENT_INVALID_TOKEN
   ├──► iss no válido → 401 AGENT_INVALID_TOKEN
   ├──► aud no coincide → 401 AGENT_INVALID_TOKEN
   │
   ▼
8. Verificar scopes para endpoint
   │
   ├──► Scope insuficiente → 403 AGENT_FORBIDDEN
   │
   ▼
9. Verificar rate limits por tenant
   │
   ├──► Rate limit excedido → 429 AGENT_RATE_LIMITED
   │
   ▼
10. Autenticación exitosa
    │
    ▼
11. Propagar claims al servicio
    (sub, name, email, tenant_id, scope)
```

### 4.3 Flujo de Refresh Token (JWT)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│               FLUJO DE REFRESH TOKEN                         │
└────────────────────────────────────────────────────────────┘

1. Cliente tiene access token expirado o próximo a expirar
   │
   ▼
2. Envía request de refresh
   POST /api/v1/auth/refresh
   Content-Type: application/json
   {
     "refreshToken": "rt_..."
   }
   │
   ▼
3. Gateway valida refresh token
   │
   ├──► Inválido → 401 AGENT_INVALID_TOKEN
   ├──► Revocado → 401 AGENT_INVALID_TOKEN
   ├──► Expirado → 401 AGENT_TOKEN_EXPIRED
   │
   ▼
4. Generar nuevo access token
   │
   ▼
5. Generar nuevo refresh token (rotation)
   │
   ▼
6. Responder con nuevos tokens
   200 OK
   {
     "accessToken": "new_jwt...",
     "refreshToken": "new_rt...",
     "expiresIn": 3600
   }
```

---

## 5. Headers de Autenticación

### 5.1 Headers Request

| Header | ejemplo | Descripción |
|--------|----------|-------------|
| `Authorization` | `Bearer eyJ...` | JWT token |
| `X-API-Key` | `sk-abc123...` | API Key |
| `X-Request-ID` | `req-abc123` | Request ID único |

**Nota**: Solo usar uno: `Authorization` o `X-API-Key`, no ambos.

### 5.2 Headers de Respuesta

| Header | Ejemplo | Descripción |
|--------|----------|-------------|
| `X-RateLimit-Limit` | `60` | Límite de requests |
| `X-RateLimit-Remaining` | `45` | Requests restantes |
| `X-RateLimit-Reset` | `1705329000` | Timestamp de reset |

---

## 6. Códigos de Error de Autenticación

### 6.1 Errores de API Key

| Código | HTTP | Descripción |
|--------|------|-------------|
| AGENT_UNAUTHORIZED | 401 | API Key no proporcionada |
| AGENT_INVALID_TOKEN | 401 | API Key inválida |
| AGENT_TOKEN_EXPIRED | 401 | API Key expirada |

### 6.2 Errores de JWT

| Código | HTTP | Descripción |
|--------|------|-------------|
| AGENT_UNAUTHORIZED | 401 | JWT no proporcionado |
| AGENT_INVALID_TOKEN | 401 | JWT inv��lido omalformado |
| AGENT_TOKEN_EXPIRED | 401 | JWT expirado |
| AGENT_FORBIDDEN | 403 | Scope insuficiente |

### 6.3 Errores Comunes

**AGENT_UNAUTHORIZED**

```json
{
  "error": {
    "code": "AGENT_UNAUTHORIZED",
    "message": "Token de autenticación requerido",
    "details": [],
    "trace_id": "abc-123-def"
  }
}
```

**AGENT_INVALID_TOKEN**

```json
{
  "error": {
    "code": "AGENT_INVALID_TOKEN",
    "message": "Token proporcionado no es válido",
    "details": [],
    "trace_id": "abc-123-def"
  }
}
```

**AGENT_FORBIDDEN**

```json
{
  "error": {
    "code": "AGENT_FORBIDDEN",
    "message": "No tiene permiso para acceder a este recurso",
    "details": [
      {
        "field": "scope",
        "message": "Se requiere 'agent:chat', tiene 'agent:text'",
        "type": "insufficient_scope"
      }
    ],
    "trace_id": "abc-123-def"
  }
}
```

---

## 7. Cifrado y Seguridad

### 7.1 Cifrado en Tránsito

| Componente | Protocolo | Notes |
|-----------|-----------|-------|
| Cliente → API | TLS 1.2+ | HTTPS obligatorio |
| API → gRPC | TLS (futuro) | mTLS planeado |
| gRPC → DB | TLS | Conexión cifrada |

### 7.2 Cifrado en Reposo

- API Keys cifradas en base de datos (AES-256).
- JWT no almacena datos sensibles.
- Secrets en vault.

### 7.3 Best Practices

1. **No exponer tokens en logs**.
2. **Usar HTTPS exclusivamente**.
3. **Rotar tokens regularmente**.
4. **Revocar tokens comprometidos**.
5. **Usar HTTPS para tokens short-lived**.

---

## 8. Rate Limiting por Tier

### 8.1 Límites por Tier

| Tier | Requests/minuto | Burst | Conexiones |
|------|----------------|-------|----------|
| Free | 10 | 15 | 5 |
| Basic | 60 | 100 | 20 |
| Premium | 300 | 500 | 50 |
| Enterprise | Custom | Custom | Custom |

### 8.2 Implementación

```
Token Bucket Algorithm:
- Capacidad: burst limit
- Refill rate: requests/segundo
- Cada request consume 1 token
- Si bucket vacío → 429
```

### 8.3 Headers de Rate Limiting

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1705329000
Retry-After: 45
```

---

## 9. Ejemplos de Uso

### 9.1 Usar API Key

```bash
# Request
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk-a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6" \
  -d '{"prompt": "Hola"}'

# Response (sin auth)
{
  "error": {
    "code": "AGENT_UNAUTHORIZED",
    "message": "Token de autenticación requerido",
    "trace_id": "abc-123-def"
  }
}
```

### 9.2 Usar JWT

```bash
# Request
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -d '{"prompt": "Hola"}'

# Response (exitoso)
{
  "result": "¡Hola! ¿En qué puedo ayudarte?",
  "success": true,
  "error": "",
  "metadata": {...}
}
```

### 9.3 Token Expired

```bash
# Request (token expirado)
curl -X POST https://api.agentcloud.ai/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ..." \
  -d '{"prompt": "Hola"}'

# Response
{
  "error": {
    "code": "AGENT_TOKEN_EXPIRED",
    "message": "El token ha expirado. Use el refresh token para obtener uno nuevo.",
    "trace_id": "abc-123-def"
  }
}
```

---

## 10. Estado Actual vs Estado Objetivo

### 10.1 Estado Actual

- No hay validación de autenticación.
- No hay autorización de scopes.
- No hay rate limiting.
- Headers no implementados.

### 10.2 Estado Objetivo (Implementación Planned)

**Fase 1** (Inmediata):
- API Key validation.
- JWT validation básico.

**Fase 2** (Corto plazo):
- Scopes por endpoint.
- Rate limiting por tier.

**Fase 3** (Medio plazo):
- OAuth2 integration.
- mTLS para gRPC.

---

## 11. Referencias

- [Endpoints](./endpoints/agent-rest.md)
- [Errores](./errors/error-codes.md)
- [Architecture](./overview/architecture.md)