# Entidades principales

## Conversation
Representa interacción usuario-agente persistida.
Campos: `id`, `session_id`, `user_message`, `agent_response`, `model_used`, `metadata`, `created_at`, `updated_at`.

## Message
Representa mensajes de granularidad fina por conversación.

## Skill
Representa capacidad configurable habilitada/deshabilitada.

## ImageAnalysis
Representa análisis de imagen persistido.

## Notas de consistencia
- El esquema SQL Java y entidades SQLAlchemy Python deben converger para evitar drift.
