# Chat Skill

## 1. Propósito
Resolver interacciones conversacionales multi-turno manteniendo contexto de sesión y registrando evidencia de interacción.

## 2. Contexto dentro del proyecto
Esta skill soporta el flujo principal de producto: “hablar con el agente” desde la API REST `/chat`.

## 3. Responsabilidades principales
- Recibir mensaje + sessionId.
- Invocar motor Gemini en modo conversación.
- Retornar respuesta textual.
- Persistir intercambio en conversación.

## 4. Entradas esperadas
- `message` (string no vacío).
- `session_id` (string).
- `conversation_id` (opcional en frontera REST).

Ejemplo:
```json
{"prompt":"Analiza este diseño","sessionId":"s-42"}
```

## 5. Salidas esperadas
- Texto de respuesta.
- Señal de éxito/error.

## 6. Flujo operativo
1. Validar payload mínimo.
2. Construir request gRPC `ConversationRequest`.
3. Ejecutar `Chat` en Python.
4. Procesar con Gemini.
5. Persistir conversación.
6. Devolver `AgentResponse`.

## 7. Reglas de comportamiento
- Rechazar prompts vacíos.
- Limitar tamaño de entrada.
- No exponer trazas internas en errores al cliente.

## 8. Casos de uso
- **Soporte técnico interno**: analizar logs pegados por usuario.
- **Asistente de arquitectura**: comparar alternativas de diseño.
- **Pre-review de PR**: sugerir mejoras antes de CI.

## 9. Dependencias
API REST, cliente gRPC, servidor Python, Gemini API, repositorio de conversaciones.

## 10. Errores y casos límite
- Timeout del proveedor IA.
- SessionId nulo o malformado.
- Persistencia DB no disponible.

## 11. Criterios de aceptación
- Respuesta en formato estándar.
- Persistencia correcta cuando hay éxito.
- Manejo controlado de errores con códigos definidos.

## 12. Futuras mejoras
- Soporte streaming token a token.
- Memoria resumida por sesión para eficiencia de contexto.
