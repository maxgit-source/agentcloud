# Catálogo de Códigos de Error - Especificación Extensa

## 1. Introducción a la Gestión de Errores

### 1.1 Propósito

Este documento establece el catálogo completo de códigos de error de la API de AgentCloud. Los códigos de error proporcionan una forma estructurada y accionable de comunicar fallos, permitiendo a los clientes responder apropiadamente a diferentes situaciones de error.

Cada código de error incluye:
- Descripción clara del problema.
- Causas comunes.
- Acción recomendada para el cliente.
- Códigos HTTP correspondientes.

### 1.2 Principios de Diseño

**1.2.1 Errors Accionables**

Cada mensaje de error debe permitir al cliente tomar una acción específica:
- Si es error de validación → Corregir y reintentar.
- Si es error de autenticación → Obtener credenciales.
- Si es error de recursos → Reducir frecuencia.

**1.2.2 Trazabilidad**

Todo error incluye un trace_id para debugging:
- Permite correlacionar logs entre componentes.
- Facilita el soporte técnico.
- Posibilita análisis post-mortem.

**1.2.3 Consistencia**

Los errores siguen una estructura uniforme:
- Código de error único.
- Mensaje legible para humanos.
- Details opcionales específicos.
- trace_id obligatorio.

---

## 2. Errores de Cliente (4xx)

### 2.1 Errores de Validación

#### AGENT_VALIDATION_ERROR

**Código HTTP**: 400 Bad Request

**Descripción**: Los datos proporcionados no cumplen con las validaciones definidas.

**Causas Comunes**:
- Campo obligatorio faltante.
- Tipo de dato incorrecto.
- Longitud fuera de límites.
- Formato inválido.

**Mensaje de Ejemplo**:
```
El campo 'prompt' es obligatorio y debe tener entre 1 y 8000 caracteres
```

**Detalles**:
```json
[
  {
    "field": "prompt",
    "message": "Este campo es obligatorio",
    "type": "required"
  }
]
```

**Acción del Cliente**:
1. Revisar el campo especificado en `details`.
2. Corregir según las validaciones.
3. Reintentar el request.

---

#### AGENT_INVALID_FORMAT

**Código HTTP**: 400 Bad Request

**Descripción**: El formato del payload no es válido o no se puede parsear.

**Causas Comunes**:
- JSON malformado.
- Content-Type incorrecto.
- Encoding no soportado.

**Mensaje de Ejemplo**:
```
El payload debe ser JSON válido
```

**Detalles**:
```json
[
  {
    "field": "content-type",
    "message": "Debe ser 'application/json'",
    "type": "invalid_type"
  }
]
```

**Acción del Cliente**:
1. Verificar el Content-Type header.
2. Asegurar que el body es JSON válido.
3. Reintentar.

---

#### AGENT_TOO_LARGE

**Código HTTP**: 413 Payload Too Large

**Descripción**: El payload excede el tamaño máximo permitido.

**Causas Comunes**:
- Prompt demasiado largo.
- Imagen que excede 10MB.
- Contexto muy extenso.

**Mensaje de Ejemplo**:
```
El payload excede el límite de 10MB
```

**Acción del Cliente**:
1. Reducir tamaño del payload.
2. Dividir en multiple requests.
3. Comprimir si es posible.

---

### 2.2 Errores de Autenticación

#### AGENT_UNAUTHORIZED

**Código HTTP**: 401 Unauthorized

**Descripción**: La autenticación es requerida o inválida.

**Causas Comunes**:
- Token faltante.
- Token expirado.
- Token con firma inválida.
- API key inválida.

**Mensaje de Ejemplo**:
```
Token de autenticación requerido. Proporcione un API key o JWT válido.
```

**Acción del Cliente**:
1. Obtener credenciales válidas.
2. Incluir en headers apropiados.
3. Reintentar.

---

#### AGENT_INVALID_TOKEN

**Código HTTP**: 401 Unauthorized

**Descripción**: El token proporcionado es inválido o no se puede validar.

**Causas Comunes**:
- Firma no coincide.
- Token manipulado.
- Claims inválidos.

**Mensaje de Ejemplo**:
```
El token proporcionado no es válido. Verifique su clave secreta.
```

**Acción del Cliente**:
1. Verificar la clave secreta.
2. Regenerar el token.
3. Usar el método de autenticación correcto.

---

#### AGENT_TOKEN_EXPIRED

**Código HTTP**: 401 Unauthorized

**Descripción**: El token ha expirado.

**Causas Comunes**:
- Token más allá de expiración.
- Refresh token usado incorrectamente.

**Mensaje de Ejemplo**:
```
El token ha expirado. Use el refresh token para obtener uno nuevo.
```

**Acción del Cliente**:
1. Usar refresh token.
2. Obtener nuevos credentials.
3. Actualizar stored tokens.

---

### 2.3 Errores de Autorización

#### AGENT_FORBIDDEN

**Código HTTP**: 403 Forbidden

**Descripción**: El cliente no tiene permisos para el recurso solicitado.

**Causas Comunes**:
- Scope insuficiente.
- Permisos insuficientes.
- Recurso de otro usuario.

**Mensaje de Ejemplo**:
```
No tiene permiso para acceder a este recurso. Se requiere el scope 'agent:chat'.
```

**Acción del Cliente**:
1. Verificar scopes del token.
2. Solicitar permisos adicionales.
3. Contactar al administrador.

---

#### AGENT_INSUFFICIENT_SCOPE

**Código HTTP**: 403 Forbidden

**Descripción**: El token no tiene los scopes requeridos.

**Mensaje de Ejemplo**:
```
Scope insuficiente. Tiene: [agent:text], requiere: [agent:admin]
```

**Acción del Cliente**:
1. Solicitar token con scopes correctos.
2. Usar credenciales con permisos.
3. Reintentar.

---

### 2.4 Errores de Recurso

#### AGENT_NOT_FOUND

**Código HTTP**: 404 Not Found

**Descripción**: El recurso solicitado no existe.

**Causas Comunes**:
- ID de conversación inexistente.
- Recurso eliminado.
- URL incorrecta.

**Mensaje de Ejemplo**:
```
No se encontró la conversación con ID: 550e8400-e29b-41d4-a716-446655440000
```

**Acción del Cliente**:
1. Verificar el ID del recurso.
2. Listar recursos disponibles.
3. Crear nuevo recurso si es necesario.

---

#### AGENT_CONFLICT

**Código HTTP**: 409 Conflict

**Descripción**: El estado actual del recurso conflict con la operación.

**Causas Comunes**:
- Crear duplicado.
- Actualizar recurso modificado.
- Estado incompatible.

**Mensaje de Ejemplo**:
```
La conversación ya existe con este sessionId. Use el conversationId existente.
```

**Acción del Cliente**:
1. Usar el ID existente.
2. Actualizar el recurso.
3. Eliminar y recrear.

---

### 2.5 Errores de Rate Limiting

#### AGENT_RATE_LIMITED

**Código HTTP**: 429 Too Many Requests

**Descripción**: Se ha excedido el límite de requests.

**Causas Comunes**:
- Demasiadas solicitudes.
- Sin cooldown entre requests.
- Batch no autorizado.

**Mensaje de Ejemplo**:
```
Límite de rate excedido. Máximo 60 requests/minuto. Intente de nuevo en 45 segundos.
```

**Headers de Respuesta**:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1705329000
```

**Acción del Cliente**:
1. Esperar el tiempo indicado.
2. Reducir frecuencia de requests.
3. Implementar exponential backoff.

---

### 2.6 Errores de Negocio

#### AGENT_MODEL_ERROR

**Código HTTP**: 422 Unprocessable Entity

**Descripción**: El modelo de IA no puede procesar la solicitud.

**Causas Comunes**:
- Prompt incompatible con modelo.
- Contenido no permitido.
- Límite de tokens excedido.

**Mensaje de Ejemplo**:
```
El modelo no pudo generar una respuesta. Por favor, simplifique el prompt.
```

**Acción del Cliente**:
1. Simplificar el prompt.
2. Reducir tamaño.
3. Reintentar.

---

#### AGENT_SESSION_EXPIRED

**Código HTTP**: 410 Gone

**Descripción**: La sesión ha expirado y ya no está disponible.

**Causas Comunes**:
- Tiempo de inactividad excedido.
- Sesión eliminada.
- Lifetime expirado.

**Mensaje de Ejemplo**:
```
La sesión ha expirado. Por favor, cree una nueva sesión.
```

**Acción del Cliente**:
1. Crear nueva sesión.
2. Usar nueva sessionId.
3. Continuar conversación.

---

#### AGENT_IMAGE_NOT_FOUND

**Código HTTP**: 404 Not Found

**Descripción**: La imagen especificada no existe o no es accesible.

**Causas Comunes**:
- URL no encontrada.
- Ruta local no existe.
- Permisos insuficientes.

**Mensaje de Ejemplo**:
```
No se encontró la imagen en la ruta especificada: /images/error.png
```

**Acción del Cliente**:
1. Verificar la URL/ruta.
2. Verificar permisos de acceso.
3. Usar imagen válida.

---

#### AGENT_QUOTA_EXCEEDED

**Código HTTP**: 422 Unprocessable Entity

**Descripción**: Se ha excedido la cuota de uso.

**Causas Comunes**:
- Límite de tokens mensual.
- Límite de conversaciones.
- Límite de imágenes.

**Mensaje de Ejemplo**:
```
Cuota de tokens mensuales excedida. 5000/5000 tokens usados.
```

**Acción del Cliente**:
1. Esperar al próximo ciclo.
2. Actualizar plan.
3. Contactar a ventas.

---

## 3. Errores de Servidor (5xx)

### 3.1 Errores de Componentes

#### AGENT_INTERNAL_ERROR

**Código HTTP**: 500 Internal Server Error

**Descripción**: Error inesperado en el servidor.

**Causas Comunes**:
- Excepción no manejada.
- Error de código.
- Inconsistencia de datos.

**Mensaje de Ejemplo**:
```
Error interno del servidor. Por favor, intente más tarde.
```

**trace_id**: Obligatorio para debugging.

**Acción del Cliente**:
1. Guardar el trace_id.
2. Reintentar con backoff.
3. Contactar soporte si persiste.

---

#### AGENT_NOT_IMPLEMENTED

**Código HTTP**: 501 Not Implemented

**Descripción**: La funcionalidad solicitada no está implementada.

**Causas Comunes**:
- Feature en desarrollo.
- Feature no soportada.
- Endpoint no habilitado.

**Mensaje de Ejemplo**:
```
Esta funcionalidad aún no está implementada.
```

**Acción del Cliente**:
1. Verificar documentación.
2. Usar alternativa documented.
3. Esperar actualización.

---

### 3.2 Errores de Disponibilidad

#### AGENT_UNAVAILABLE

**Código HTTP**: 503 Service Unavailable

**Descripción**: El servicio no está disponible temporalmente.

**Causas Comunes**:
- Mantenimiento.
- Sobrecarga.
- Dependencia caído.

**Mensaje de Ejemplo**:
```
Servicio temporalmente no disponible. Mantenimiento programado.
```

**Retry-After**: Header opcional con tiempo.

**Acción del Cliente**:
1. Esperar tiempo indicado.
2. Reintentar automáticamente.
3. Verificar status page.

---

### 3.3 Errores de Upstream

#### AGENT_UPSTREAM_TIMEOUT

**Código HTTP**: 504 Gateway Timeout

**Descripción**: Timeout esperando respuesta del upstream.

**Causas Comunes**:
- gRPC lento.
- Modelo ocupado.
- Query lenta.

**Mensaje de Ejemplo**:
```
Timeout esperando respuesta del modelo. Intente de nuevo.
```

**Acción del Cliente**:
1. Reintentar con backoff.
2. Reducir complejidad.
3. Verificar status.

---

#### AGENT_UPSTREAM_UNAVAILABLE

**Código HTTP**: 502 Bad Gateway

**Descripción**: El servicio upstream no está disponible.

**Causas Comunes**:
- gRPC caído.
- Base de datos caída.
- Modelo no disponible.

**Mensaje de Ejemplo**:
```
El servicio de procesamiento no está disponible.
```

**Acción del Cliente**:
1. Reintentar más tarde.
2. Verificar status page.
3. Contactar soporte.

---

## 4. Tabla de Referencia Rápida

### 4.1 Códigos por Categoría

| Código | HTTP | Categoría | Severity |
|--------|------|----------|----------|
| AGENT_VALIDATION_ERROR | 400 | Cliente | Baja |
| AGENT_INVALID_FORMAT | 400 | Cliente | Baja |
| AGENT_TOO_LARGE | 413 | Cliente | Baja |
| AGENT_UNAUTHORIZED | 401 | Cliente | Media |
| AGENT_INVALID_TOKEN | 401 | Cliente | Media |
| AGENT_TOKEN_EXPIRED | 401 | Cliente | Media |
| AGENT_FORBIDDEN | 403 | Cliente | Media |
| AGENT_NOT_FOUND | 404 | Cliente | Baja |
| AGENT_CONFLICT | 409 | Cliente | Baja |
| AGENT_RATE_LIMITED | 429 | Cliente | Media |
| AGENT_MODEL_ERROR | 422 | Cliente | Media |
| AGENT_SESSION_EXPIRED | 410 | Cliente | Baja |
| AGENT_IMAGE_NOT_FOUND | 404 | Cliente | Baja |
| AGENT_QUOTA_EXCEEDED | 422 | Cliente | Alta |
| AGENT_INTERNAL_ERROR | 500 | Servidor | Alta |
| AGENT_NOT_IMPLEMENTED | 501 | Servidor | Media |
| AGENT_UNAVAILABLE | 503 | Servidor | Alta |
| AGENT_UPSTREAM_TIMEOUT | 504 | Servidor | Alta |
| AGENT_UPSTREAM_UNAVAILABLE | 502 | Servidor | Alta |

### 4.2 Actions por Código

| Código | Acción del Cliente |
|--------|-------------------|
| AGENT_VALIDATION_ERROR | Corregir datos y reintentar |
| AGENT_UNAUTHORIZED | Obtener token y reintentar |
| AGENT_FORBIDDEN | Solicitar permisos |
| AGENT_NOT_FOUND | Verificar ID y reintentar |
| AGENT_RATE_LIMITED | Esperar y reducir frecuencia |
| AGENT_INTERNAL_ERROR | Reintentar con backoff |
| AGENT_UNAVAILABLE | Esperar y reintentar |

---

## 5. Estructura de Respuesta de Error

### 5.1 Estructura Completa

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

### 5.2 Mapeo a Headers

| Campo | Header HTTP |
|-------|-----------|
| trace_id | X-Trace-ID |

### 5.3 Códigos HTTP a Mapeo

| Código HTTP | Respuesta Típica |
|------------|----------------|
| 400 | Validar request |
| 401 | Autenticar |
| 403 | Autorizar |
| 404 | Verificar recurso |
| 409 | Resolver conflicto |
| 422 | Ajustar negocio |
| 429 | Reducir frecuencia |
| 500 | Reintentar |
| 502 | Verificar servicio |
| 503 | Esperar |
| 504 | Reintentar |

---

## 6. Mejores Prácticas

### 6.1 Para Clientes

1. **Manejar todos los códigos**: No asumir que solo 200 es éxito.
2. **Guardar trace_id**: Para debugging y soporte.
3. **Implementar retry**: Con backoff exponencial.
4. **Mostrar errores legibles**: A usuarios finales.
5. **Logging**: Registrar errores para análisis.

### 6.2 Para Desarrolladores

1. **Usar códigos correctos**: No retornar 200 para errores.
2. **Incluir trace_id**: Siempre.
3. **Mensajes útiles**: Para debugging.
4. **Detalles específicos**: Para validación.
5. **Consistencia**: Mismos errores para mismas situaciones.

---

## 7. Referencias

- [Endpoints](./endpoints/agent-rest.md)
- [Schemas](./schemas/request-response-models.md)
- [Autenticación](./authentication/auth-flow.md)