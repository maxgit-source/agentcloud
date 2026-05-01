# Estrategia de Pruebas de API - Especificación Extensa

## 1. Introducción a Testing

### 1.1 Propósito

Este documento establece la estrategia completa de pruebas para la API de AgentCloud. El objetivo es asegurar que laAPI cumple con sus contratos, maneja errores correctamente, es segura y resiste condiciones adversas.

La estrategia sigue el principio de "testing como especificación": las pruebas documentan el comportamiento esperado y sirven como verificación de evolución.

### 1.2 Pirámide de Testing

```
                    ▲
                   /│\          E2E Tests
                  / │ \         (End-to-End)
                 /  │  \        (Contratos completos)
                /───┼───\
               /    │    \      Integration Tests
              /     │     \     (Múltiples componentes)
             /──────┼──────\    Service Tests
            /       │      \   (API + DB + gRPC)
           /────────┼───────\  Unit Tests
          /         │        \(Funciones individuales)
         /──────────┴────────\
        │          │          │ Contract Tests
        │          │          │ (REST + gRPC contracts)
        └──────────┴─────────┘
        
        ▲
        │ Frecuencia
        ▼
```

### 1.3 Coverage Targets

| Nivel | Target Coverage | Frecuencia |
|-------|--------------|-----------|
| Unit | 80%+ | Cada commit |
| Contract | 100% | Cada PR |
| Integration | 90% | Cada build |
| E2E | Core flows | Cada release |

---

## 2. Pruebas Unitarias

### 2.1 Scope

Las pruebas unitarias verifican funciones individuales aisladamente:
- Validadores.
- Mappers.
- Utilidades.
- Handlers.

### 2.2 Ejemplo: Validador de ChatRequest

```java
// Java/JUnit
class ChatRequestValidatorTest {
    
    @Test
    void prompt_válido() {
        ChatRequest request = new ChatRequest();
        request.setPrompt("Hola");
        
        ValidationResult result = validator.validate(request);
        
        assertTrue(result.isValid());
    }
    
    @Test
    void prompt_vacío_rechazado() {
        ChatRequest request = new ChatRequest();
        request.setPrompt("");
        
        ValidationResult result = validator.validate(request);
        
        assertFalse(result.isValid());
        assertEquals("prompt", result.getErrors().get(0).getField());
    }
    
    @Test
    void prompt_excede_límite_rechazado() {
        ChatRequest request = new ChatRequest();
        request.setPrompt("x".repeat(8001));
        
        ValidationResult result = validator.validate(request);
        
        assertFalse(result.isValid());
    }
}
```

### 2.3 Ejemplo: Mapper DTO a Protobuf

```java
class DtoToProtobufMapperTest {
    
    @Test
    void chatRequest_a_grpcMessage() {
        ChatRequest rest = new ChatRequest();
        rest.setPrompt("Test");
        rest.setSessionId("session-1");
        
        ChatRequest grpc = mapper.toGrpc(rest);
        
        assertEquals("Test", grpc.getPrompt());
        assertEquals("session-1", grpc.getSessionId());
    }
}
```

### 2.4 Cobertura Esperada

| Componente | Coverage Target |
|-----------|----------------|
| Validators | 90% |
| Mappers | 90% |
| Services | 80% |
| Controllers | 70% |

---

## 3. Pruebas de Contrato

### 3.1 Contrato REST

**Herramienta**: REST Assured, Postman, Karate

**Contratos a verificar**:

| Endpoint | Método | Status Code | Contrato Request | Contrato Response |
|----------|--------|------------|--------------|---------------|
| /chat | POST | 200 | ChatRequest | ChatResponse | 
| /chat | POST | 400 | Inválido | ErrorResponse |
| /text | POST | 200 | TextRequest | TextResponse |
| /image | POST | 200 | ImageRequest | ImageResponse |
| /task | POST | 200 | TaskRequest | TaskResponse |
| /health | GET | 200 | N/A | HealthResponse |

**Ejemplo: Contract Test Chat OK**:

```java
class ChatContractTest {
    
    @Test
    void chat_200_con_payload_correcto() {
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(200)
            .contentType("application/json")
            .body("success", equalTo(true))
            .body("result", notNullValue());
    }
}
```

**Ejemplo: Contract Test Validation Error**:

```java
class ChatValidationContractTest {
    
    @Test
    void prompt_vacío_retorna_400() {
        given()
            .contentType("application/json")
            .body("{\"prompt\": \"\"}")
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(400)
            .body("error.code", equalTo("AGENT_VALIDATION_ERROR"));
    }
}
```

### 3.2 Contrato gRPC

**Herramienta**: grpc-testing, BloomRPC

**Verificaciones**:
- Serialización/deserialización de mensajes.
- Comportamiento de campos opcionales.
- Comportamiento de campos reserved.
- Nombres de campos correctos.

```protobuf
// test.proto
message ChatRequestTest {
  string prompt = 1;
  string session_id = 2;
  // Verificar: chatRequest.toBuilder().build() funciona
}
```

### 3.3 Contract Test Suite

| Suite | Descripción | Frecuencia |
|-------|-----------|-----------|
| Happy Path | Casos exitosos principales | Cada build |
| Validation | Errores de validación | Cada build |
| Edge Cases | Límites y Boundary | Cada build |
| Errors | Todos los códigos de error | Cada PR |

---

## 4. Pruebas de Integración

### 4.1 Docker Compose Setup

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: ./api
    ports:
      - "8080:8080"
    environment:
      - GRPC_HOST=agent:50051
    depends_on:
      - agent
      - postgres
  
  agent:
    build: ./agent
    ports:
      - "50051:50051"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - DB_HOST=postgres
    depends_on:
      - postgres
  
  postgres:
    image: postgres:15
    ports:
      - "5432:5432"
```

### 4.2 Test Categories

#### 4.2.1 Database Integration

```java
class DatabaseIntegrationTest {
    
    @Test
    void conversaciones_se_persisten() {
        ChatRequest request = new ChatRequest();
        request.setPrompt("Test");
        
        Response response = client.chat(request);
        
        assertNotNull(response.getConversationId());
        
        Conversation conv = db.find(response.getConversationId());
        assertNotNull(conv);
    }
}
```

#### 4.2.2 gRPC Integration

```java
class GrpcIntegrationTest {
    
    @Test
    void proxy_pasa_a_backend() {
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(anyOf(is(200), is(502)));
    }
}
```

### 4.3 Environment Variables

```
TEST_DB_HOST=localhost
TEST_DB_PORT=5432
TEST_DB_NAME=agentcloud_test
TEST_GEMINI_KEY=test-key
TEST_GRPC_HOST=localhost
TEST_GRPC_PORT=50051
```

---

## 5. Pruebas de Resiliencia

### 5.1 Timeout Tests

**Escenarios**:

| Escenario | Comportamiento Esperado |
|----------|--------------------|
| gRPC timeout | Retorna 504 |
| Gemini timeout | Retorna 504 |
| DB timeout | Retorna 500 |

**Test**: 

```java
class TimeoutResilienceTest {
    
    @Test
    void grpc_timeout_retorna_504() {
        // Configurar mock para delay > timeout
        grpcMock.setDelay(35000);
        
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(504)
            .body("error.code", equalTo("AGENT_UPSTREAM_TIMEOUT"));
    }
}
```

### 5.2 Unavailable Tests

**Escenarios**:

| Escenario | Comportamiento Esperado |
|----------|---------------------|
| gRPC caído | Retorna 502 |
| DB caída | Retorna 500 |
| Gemini no disponible | Retorna 503 |

**Test**:

```java
class UnavailableResilienceTest {
    
    @Test
    void grpc_caído_retorna_502() {
        grpcMock.shutdown();
        
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(502)
            .body("error.code", equalTo("AGENT_UPSTREAM_UNAVAILABLE"));
    }
}
```

### 5.3 Retry Tests

**Verificación**:

- Retry automático en errores transitorios.
- Exponential backoff.
- Límite de reintentos.

```java
class RetryResilienceTest {
    
    @Test
    void retry_en_transient_error() {
        grpcMock.failNTimes(2).thenSuccess();
        
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(200);
    }
}
```

### 5.4 Circuit Breaker Tests

```java
class CircuitBreakerTest {
    
    @Test
    void circuit_breaker_ Abre_after_failures() {
        // 5 failures consecutivos
        for (int i = 0; i < 5; i++) {
            grpcMock.fail();
            client.chat(chatRequest());
        }
        
        // Ahora debe fallar inmediatamente
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(502);  // Fast fail
    }
}
```

---

## 6. Pruebas de Seguridad

### 6.1 Input Validation Tests

**SQL Injection**:

```java
class SecuritySqlInjectionTest {
    
    @Test
    void sql_injection_en_prompt() {
        given()
            .contentType("application/json")
            .body("{\"prompt\": \"'; DROP TABLE conversations; --\"}")
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(anyOf(is(200), is(400)));
    }
}
```

**XSS**:

```java
class SecurityXssTest {
    
    @Test
    void xss_en_prompt() {
        given()
            .contentType("application/json")
            .body("{\"prompt\": \"<script>alert(1)</script>\"}")
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(anyOf(is(200), is(400)));
    }
}
```

### 6.2 Payload Size Tests

```java
class SecurityPayloadSizeTest {
    
    @Test
    void payload_muy_grande_rechazado() {
        String hugePayload = "x".repeat(11 * 1024 * 1024); // 11MB
        
        given()
            .contentType("application/json")
            .body(hugePayload)
        .when()
            .post("/api/v1/agent/text")
        .then()
            .statusCode(413);
    }
}
```

### 6.3 Authentication Tests

```java
class SecurityAuthTest {
    
    @Test
    void sin_auth_retorna_401() {
        given()
            .contentType("application/json")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(401);
    }
    
    @Test
    void api_key_inválida_retorna_401() {
        given()
            .contentType("application/json")
            .header("X-API-Key", "invalid")
            .body(chatRequest())
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(401);
    }
}
```

### 6.4 Authorization Tests

```java
class SecurityAuthorizationTest {
    
    @Test
    void scope_insuficiente_retorna_403() {
        // Token con solo agent:text
        given()
            .contentType("application/json")
            .header("Authorization", "Bearer jwt_text_only")
            .body(chatRequest())  // requiere agent:chat
        .when()
            .post("/api/v1/agent/chat")
        .then()
            .statusCode(403);
    }
}
```

---

## 7. Pruebas de Carga

### 7.1 Herramientas

| Herramienta | Propósito |
|------------|-----------|
| k6 | Carga scriptable |
| Locust | Python-based |
| JMeter | GUI-based |
| wrk | Ligero |

### 7.2 k6 Example

```javascript
// load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 10 },
    { duration: '1m', target: 50 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function() {
  const payload = JSON.stringify({
    prompt: 'Test message',
  });
  
  const res = http.post(
    'https://api.agentcloud.ai/api/v1/agent/chat',
    payload,
    {
      headers: {
        'Content-Type': 'application/json',
        'X-API-Key': __ENV.API_KEY,
      },
    }
  );
  
  check(res, {
    'status 200': (r) => r.status === 200,
  });
  
  sleep(1);
}
```

### 7.3 Métricas de Carga

| Métrica | Target | Priority |
|---------|--------|----------|
| p95 latency | < 500ms | Alta |
| p99 latency | < 1s | Media |
| Error rate | < 1% | Alta |
| Throughput | > 50 RPS | Media |

---

## 8. Pruebas de Contrato por Esquema

### 8.1 JSON Schema Validation

```java
class SchemaValidationTest {
    
    static JsonSchema chatResponseSchema = new JsonSchema(
        new File("schemas/chat-response-v1.json")
    );
    
    @Test
    void chat_response_match_schema() {
        Response response = client.chat(chatRequest());
        
        assertTrue(chatResponseSchema.validate(response.asString()).isValid());
    }
}
```

### 8.2 OpenAPI Contract Validation

```bash
# CLI
npx @apidevtools/swagger-cli validate ./openapi.yaml
```

---

## 9. Ejecución de Pruebas

### 9.1 Maven Commands

```bash
# Unit tests
mvn test

# Contract tests
mvn test -Dtest=*ContractTest

# Integration tests
mvn verify -DskipTests=false

# All tests
mvn verify
```

### 9.2 CI Pipeline

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run unit tests
        run: mvn test
      - name: Run contract tests
        run: mvn test -Dtest=*ContractTest
      - name: Run integration tests
        run: docker-compose up -d && mvn verify
```

---

## 10. Métricas de Calidad

### 10.1 Código Coverage

| Tipo | Target |
|------|--------|
| Line coverage | 70%+ |
| Branch coverage | 60%+ |
| Contract coverage | 100% |

### 10.2 Security Coverage

| Tipo | Cobertura |
|------|----------|
| Input validation | 100% |
| Auth bypass | 100% |
| Error handling | 90% |

---

## 11. Referencias

- [Endpoints](./endpoints/agent-rest.md)
- [Errores](./errors/error-handling.md)
- [Architecture](./overview/architecture.md)