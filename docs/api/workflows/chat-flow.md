# Workflow: Chat
1. Cliente envía `POST /api/v1/agent/chat`.
2. Controller delega a `AgentService.chat`.
3. Java construye `ConversationRequest` y llama gRPC.
4. Python procesa mensaje con Gemini.
5. Python persiste conversación.
6. Respuesta vuelve a cliente.

## Validaciones recomendadas
- prompt no vacío.
- sessionId normalizado.
- timeout máximo total de operación.
