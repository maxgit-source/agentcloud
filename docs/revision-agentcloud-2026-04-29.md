# Revisión técnica de AgentCloud (2026-04-29)

## Resumen ejecutivo
- Se detectan riesgos críticos en secretos hardcodeados, transporte gRPC inseguro y ausencia de validación/controles de entrada.
- La arquitectura base es correcta (Java como API edge, Python como motor IA), pero hay acoplamiento fuerte por contratos poco versionados y manejo de errores homogéneo (siempre 200 en REST).
- Hay deuda técnica en persistencia Python (sesiones SQLAlchemy sin manejo de ciclo de vida) y en resiliencia (timeouts/retries/circuit breaker no aplicados en cliente gRPC Java).

## Priorización recomendada (Top 10)
1. **[P0]** Eliminar credenciales hardcodeadas y rotar secretos.
2. **[P0]** Activar **TLS/mTLS** para gRPC y restringir red interna.
3. **[P0]** Validación de inputs (Bean Validation en Java + validación server-side en Python).
4. **[P1]** Timeouts, retries y circuit breaker en llamadas gRPC Java.
5. **[P1]** Mapear errores a códigos HTTP/gRPC correctos (no responder siempre 200).
6. **[P1]** Manejo correcto de sesiones SQLAlchemy por request/unidad de trabajo.
7. **[P1]** Añadir migraciones Python o centralizar esquema en un solo owner claro.
8. **[P2]** Versionado explícito del proto y campos de idempotencia/correlation-id.
9. **[P2]** Endurecer Docker (usuarios no-root, healthchecks por app, read-only FS cuando aplique).
10. **[P2]** Observabilidad: tracing distribuido Java↔Python, métricas de latencia por método gRPC.

## Hallazgos

### Critical
- Secretos y credenciales por defecto expuestos en configuración de aplicación y compose.
- gRPC en `insecure_port` sin cifrado.
- No hay validación de request body en endpoints REST, permitiendo payloads inválidos.

### Warning
- Cliente gRPC Java usa blocking stub sin deadline explícito.
- Repositorio Python mantiene sesión DB viva como estado de instancia (riesgo de fugas/concurrencia).
- Errores atrapados genéricamente; respuesta semántica débil (`success=false`, pero HTTP 200).

### Suggestion
- Añadir contratos de error estandarizados (`code`, `message`, `details`, `trace_id`).
- Introducir DTOs separados por endpoint (evitar DTO “todoterreno”).
- Añadir tests de contrato proto (backward compatibility) y pruebas de integración docker-compose.

## Snippets de mejora

### 1) Validación en Java Controller
```java
@PostMapping("/chat")
public ResponseEntity<AgentResponse> chat(@Valid @RequestBody AgentRequest request) {
    return ResponseEntity.ok(agentService.chat(request));
}
```

### 2) Deadlines y manejo de status gRPC en Java
```java
var stub = GeminiAgentServiceGrpc
    .newBlockingStub(grpcChannel)
    .withDeadlineAfter(3, TimeUnit.SECONDS);

try {
    var response = stub.chat(req);
} catch (StatusRuntimeException e) {
    var code = e.getStatus().getCode();
    // mapear a HTTP 503/504 según corresponda
}
```

### 3) Sesión SQLAlchemy con context manager
```python
from contextlib import contextmanager

@contextmanager
def get_session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

### 4) TLS gRPC en Python (esquema)
```python
with open("certs/server.key", "rb") as f:
    private_key = f.read()
with open("certs/server.crt", "rb") as f:
    certificate_chain = f.read()

server_credentials = grpc.ssl_server_credentials([(private_key, certificate_chain)])
server.add_secure_port("0.0.0.0:50051", server_credentials)
```
