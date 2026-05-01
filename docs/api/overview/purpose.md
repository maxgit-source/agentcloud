# Propósito de la API - Contexto Completo

## 1. Contexto de Negocio

### 1.1 Visión del Producto

AgentCloud se construye como un sistema de backend que expone capacidades cognitivas avanzadas a través de una interfaz de programación de aplicaciones (API). El producto está diseñado para resolver problemas de negocio que requieren procesamiento de lenguaje natural, análisis de imágenes y ejecución de tareas con contexto, sin que el cliente necesite conocer los detalles técnicos subyacentes.

En essence, AgentCloud actúa como un "agente inteligente" que:
- Entiende instrucciones en lenguaje natural.
- Mantiene contexto conversacional a través de sesiones.
- Procesa imágenes con capacidad de prompting.
- Ejecuta tareas con contexto personalizado.
- Proporciona respuestas auditables y trazables.

### 1.2 Problemas que Resuelve

La API resuelve los siguientes problemas de negocio:

**1.2.1 Interacción Conversacional Natural**

Los sistemas tradicionales requieren interfaces rígidas con menús y opciones predefinidas. AgentCloud permite que los usuarios interactúen en lenguaje natural, manteniendo el contexto a través de múltiples intercambios. Esto es particularmente útil para:

- Soporte técnico automatizado donde el usuario describe su problema libremente.
- Assistente de arquitectura que responde preguntas técnicas.
- Pre-review de código donde el usuario pega código y recibe feedback.

**1.2.2 Procesamiento de Texto Flexible**

Más allá del chat, la API permite transformaciones textuales específicas:

- Resumen de documentos largos.
- Extracción de información estructurada.
- Generación de contenido basada en plantillas.
- Reformulación y limpieza de texto.

**1.2.3 Análisis de Imágenes Inteligente**

La capacidad de visión permite:

- Análisis de capturas de pantalla o diagramas.
- Descripción de imágenes técnicas.
- Extracción de texto de imágenes (OCR).
- Verificación visual contra especificaciones.

**1.2.4 Ejecución de Tareas Contextualizadas**

Las tareas permiten:

- Generación de checklists de Release.
- Planes de migración entre sistemas.
- Propuestas de diseño estructuradas.
- Análisis de impacto en contexto.

### 1.3 Audience Objetivo

La API está diseñada para los siguientes tipos de consumidores:

**1.3.1 Frontends de Usuario Final**

Aplicaciones web o móviles que exponen las capacidades del agente a usuarios finales. Estas aplicaciones manejan la presentación y gestión de sesión, delegando el procesamiento cognitivo a la API.

**1.3.2 Herramientas de Desarrollo**

Integraciones en IDEs, herramientas de CI/CD, o sistemas de revisión de código que utilizan el agente para tareas técnicas específicas.

**1.3.3 Orquestadores de Procesos**

Sistemas que generan workflows automatizados donde el agente participa como un paso de procesamiento de información.

**1.3.4 Webhooks y Integraciones**

Otros sistemas que envían eventos para procesamiento asíncrono por parte del agente.

### 1.4 Modelo de Consumo

El consumo de la API sigue estos patrones:

```
┌──────────────────────────────────────────────────────────────────────┐
│                      PATRÓN SINCRONO                           │
│                                                              │
│   Cliente                                                    │
│      │                                                      │
│      ▼                                                      │
│   Request HTTP ─────────────────► API Gateway                │
│      │                                                      │───────────► gRPC
│      │                                                      │           Server
│      ◄────────────── Response HTTP ◄─────────── │          │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                      PATRÓN ASÍNCRONO (FUTURO)                 │
│                                                              │
│   Cliente                                                    │
│      │                                                      │
│      ▼                                                      │
│   Request HTTP ─────────────────► API Gateway                │
│      │                         │                              │
│      │                         ▼                              │
│      ◄──────── 202 Accepted   cola de procesamiento           │
│                        │                                      │
│                        ▼                                      │
│                 Worker ──────────► Procesa                   │
│                        │                                      │
│                        ▼                                      │
│                 Webhook ◄──────── Notifica                   │
└──────────────────────────────────────────────────────────────────┘
```

El patrón asíncrono está documentado como capacidad futura.

## 2. Objetivos Técnicos

### 2.1 Abstracción de Proveedor

**Objetivo**: Los clientes no acoplan al proveedor de IA específico.

**Implementación**: La API define kontrakts independientes del modelo. Cambios en el modelo base (de Gemini a GPT-4, por ejemplo) no requieren cambios en los clientes.

**Cómo se Logra**:
- Contracts de request/response documentados.
- Semántica de operaciones bien definida.
- Códigos de error abstractos (no exponen errores específicos del modelo).

### 2.2 Contratos Estable

**Objetivo**: Los contratos de API no rompen compatibilidadbc sin versión.

**Implementación**: Cada cambio se categoriza como compatible o incompatible. Los cambios incompatibles requieren nueva versión mayor.

**Categorización de Cambios**:

| Tipo de Cambio | Ejemplo | Acción |
|--------------|---------|--------|
| Compatible | Nuevo campo opcional | No requiere versión |
| Compatible | Nuevo endpoint | No requiere versión |
| Compatible | Nuevo código de error | No requiere versión |
| Incompatible | Eliminar campo obligatorio | Nueva versión mayor |
| Incompatible | Cambiar semántica | Nueva versión mayor |
| Incompatible | Cambiar formato de respuesta | Nueva versión mayor |

### 2.3 Seguridad desde el Inicio

**Objetivo**: La seguridad no es un añadido tardío.

**Implementación**: Autenticación, autorización y validación son parte integral del diseño.

**Componentes de Seguridad**:
- Autenticación: JWT o API Key.
- Autorización: Scopes y permissions.
- Validación: Schemas y reglas de negocio.
- Rate limiting: Protection contra abuse.
- Logging: Trazabilidad para auditoría.

### 2.3 Observabilidad

**Objetivo**: Cada request es trazable y medible.

**Implementación**: Métricas, logs y trazas estructurados.

**Capacidades de Observabilidad**:
- Trace ID propagado a través de componentes.
- Métricas por endpoint, código de error y latencia.
- Logs estructurados en JSON.
- health checks para todos los componentes.

### 2.5 Manejo de Errores Estructurado

**Objetivo**: Los errores son accionables y consistentes.

**Implementación**: Taxonomía de errores conocida, con códigos específicos y mensajes útiles.

**Estructura de Error**:

```json
{
  "error": {
    "code": "AGENT_VALIDATION_ERROR",
    "message": "Descripción legible del error",
    "details": [...],  // Información específica
    "trace_id": "abc-123"  // Para debugging
  }
}
```

## 3. Alcance Funcional

### 3.1 Capabilities Implementadas

| Capability | Descripción | Caso de Uso |
|-----------|-------------|------------|
| Chat conversacional | Interacción multi-turno con memoria | Soporte técnico, asistente |
| Procesamiento de texto | Transformaciones textuales | Resumen, extracción |
| Análisis de imágenes | Visión con prompting | Análisis de screenshots |
| Ejecución de tareas | Tareas con contexto | Checklists, planes |
| Health check | Verificación de salud | Monitoreo |

### 3.2 Capabilities Documentadas como Futuro

| Capability | Estado | Dependencia |
|------------|--------|-------------|
| Streaming de respuestas | Futuro | WebSocket o SSE |
| Batch de imágenes | Futuro | Procesamiento paralelo |
| Fine-tuning | Futuro | API de modelo |
| Multi-tenant | Futuro | Aislamiento de datos |
| Webhooks | Futuro | Sistema de eventos |
| RBAC granular | Futuro | Sistema de permisos |

### 3.3 Capabilities Excluidas

| Capability | Razón |
|------------|--------|
| Chat en tiempo real (WebSocket) | Requiere arquitectura diferente |
| Video processing | No en MVP |
| Audio processing | No en MVP |
| Acceso directo a archivos | No en MVP |

## 4. No Objetivos

### 4.1 Objetivos Explícitamente Excluidos

**No vamos a implementar en la versión 1**:

- Gestión multi-tenant formal (aislamiento completo de datos entre tenants).
- Políticas de permisos por recurso granular (RBAC a nivel de campo).
- Streaming bidireccional (respuestas token-by-token).
- Batch processing de múltiples imágenes en una sola llamada.
- Fine-tuning de modelos a través de la API.

** Razones de exclusión**:
- Complejidad que retrasa el MVP.
- Requiere funcionalidades que no son críticas para el primer release.
- Pueden añadirse en versiones posteriores.

### 4.2 Restricciones Reconocidas

La versión actual tiene las siguientes limitaciones conocidas:

| Limitación | Impacto | Workaround |
|------------|--------|-----------|
| Sin streaming | Latencia percibida alta |chunking en frontend |
| Sin multi-tenant | Un solo tenant | Aislamiento por aplicación |
| Sin RBAC granular | Permisos planos | Validación en aplicación |
| Sin batch images | Una imagen por request | Múltiples requests |

## 5. Historia y Evolución

### 5.1 Motivación Original

El proyecto surge de la necesidad de un sistema que:
- Exponga capacidades de IA de forma controlada.
- Mantenga historia conversacional.
- Proporcione auditabilidad completa.
- Sea extensible para futuras capacidades.

### 5.2 Decisiones Arquitectónicas

| Decisión | Alternativa Considerada | Reason |
|---------|----------------------|-------|
| REST + gRPC | REST-only | gRPC permite evolución interna y mejor tipado |
| Python para agente | Node.js | Mejor integración con modelos de IA |
| PostgreSQL | MongoDB | ACID para conversaciones |
| Stateless REST | Stateful | Escalabilidad |

### 5.3 Evolución Prevista

**Versión 1.x** (Actual):
- Endpoints básicos.
- Autenticación básica.
- Métricas mínimas.

**Versión 2.x** (Planificado):
- Multi-tenant.
- Streaming.
- RBAC granular.

**Versión 3.x** (Visionado):
- Fine-tuning.
- Webhooks.
- Plugins.

## 6. Relación con Stakeholders

### 6.1 Stakeholders y sus Intereses

| Stakeholder | Interés | Cómo se Atiende |
|------------|---------|----------------|
| Desarrolladores de frontend | Contratos estables | API versionada |
| Operadores | Observabilidad | Métricas, logs |
| Security | Seguridad | Auth, validation |
| Producto | Features | Roadmap版本izado |
| Negocio | Revenue | Rate limiting, SLA |

### 6.2 Contracts Internos

| Contract | Partes | Descripción |
|----------|-------|-------------|
| HTTP Contract | Cliente ↔ Gateway | REST + JSON |
| gRPC Contract | Gateway ↔ Agente | Protocol Buffers |
| DB Contract | Agente ↔ PostgreSQL | SQL |

Cada contract está versionado independientemente.

## 7. Inferencias Técnicas

Basado en el código existente, hemos inferido las siguientes decisiones de implementación:

### 7.1 Stack Tecnológico

- **REST**: Java/Spring Boot (evidenciado por AgentController).
- **gRPC Server**: Python (evidenciado por el servidor Python).
- **Modelo**: Gemini (evidenciado por la integración).
- **Persistencia**: PostgreSQL (evidenciado por el código).

### 7.2 Brechas de Implementación

Las siguientes funcionalidades están en el diseño pero no implementadas:

| Feature | Estado | Evidencia |
|---------|--------|-----------|
| JWT Auth | No implementado | No validation en controller |
| Rate limiting | No implementado | No filter en código |
| Códigos HTTP correctos | Parcial | Retorna 200 con success=false |
| Circuit breaker | No implementado | No hay retry policy |

### 7.3 Roadmap de Implementación

Basado en las brechas identificadas:

**Inmediato** (Sprint actual):
- Implementar mapeo de errores correcto.
- Añadir validación básica.

**Corto plazo** (1-2 sprints):
- JWT authentication.
- Rate limiting básico.
- TLS para gRPC.

**Medio plazo** (2-4 sprints):
- Circuit breaker.
- Métricas avanzadas.
- health checks profundos.

## 8. Referencias

- [Arquitectura de la API](./architecture.md)
- [Endpoints](./endpoints/agent-rest.md)
- [Autenticación](./authentication/auth-flow.md)
- [Errores](./errors/error-handling.md)
- [Versionado](./versioning/versioning-strategy.md)