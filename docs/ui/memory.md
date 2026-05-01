# Memoria e Historial de AgentCloud - Documentación

## 1. Propósito

AgentCloud mantiene memoria persistente e historial de conversaciones para proporcionar contexto continuo, aprender de interacciones previas y personalizar la experiencia del usuario. Este sistema funciona tanto en Terminal como en App.

## 2. Arquitectura de Memoria

```
┌─────────────────────────────────────────────────────────────────┐
│                  MEMORY SYSTEM ARCHITECTURE                       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────┐
│        SHORT-TERM MEMORY            │
│  ┌─────────────────────────────┐   │
│  │ Context window activo        │   │
│  │ • Mensajes recientes       │   │
│  │ • Estado actual            │   │
│  │ • Variables de sesión     │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
                │ Transfer
                ▼
┌─────────────────────────────────────┐
│        LONG-TERM MEMORY             │
│  ┌─────────────────────────────┐   │
│  │ Historial de conversaciones      │   │
│  │ • Sesiones previas           │   │
│  │ • Códigos ejecutados        │   │
│  │ • Investigaciones realizadas    │   │
│  └─────────────────────────────┘   │
│  ┌─────────────────────────────┐   │
│  │ Knowledge Base               │   │
│  │ • Documentos aprendidos      │   │
│  │ • Información de contexto  │   │
│  │ • Preferencias de usuario   │   │
│  └─────────────────────────────┘   │
│  ┌─────────────────────────────┐   │
│  │ Learnings                    │   │
│  │ • Correcciones aplicadas     │   │
│  │ • Feedback positivo/negativo│   │
│  │ • Patrones detectados       │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

---

## 3. Short-Term Memory (Contexto)

### 3.1 Contenido

```python
CONTEXT_WINDOW = {
    # Mensajes actuales
    "messages": [
        {"role": "user", "content": "...", "timestamp": "..."},
        {"role": "assistant", "content": "...", "timestamp": "..."}
    ],
    
    # Variables de sesión actual
    "session_vars": {
        "current_language": "rust",
        "current_project": "myapp",
        "working_directory": "/path/to/project",
        "last_command": "code"
    },
    
    # Estado del agente
    "agent_state": {
        "provider": "gemini",
        "model": "gemini-2.0-flash",
        "temperature": 0.7
    }
}
```

### 3.2 Límites

- **Máximo de mensajes**: 50 en contexto
- **Máximo de tokens**: 100,000 (~80k palabras)
- **Token por mensaje promedio**: 500

---

## 4. Long-Term Memory (Historial)

### 4.1 Estructura de Sesiones

```json
// ~/.agentcloud/history/2026-01-15.json
{
    "date": "2026-01-15",
    "total_sessions": 3,
    "sessions": [
        {
            "session_id": "abc-123-def",
            "interface": "terminal",
            "start_time": "2026-01-15T10:30:00Z",
            "end_time": "2026-01-15T11:15:00Z",
            "messages": [
                {
                    "id": "msg-001",
                    "role": "user",
                    "content": "Investiga Rust async",
                    "timestamp": "2026-01-15T10:30:00Z",
                    "metadata": {
                        "type": "research"
                    }
                },
                {
                    "id": "msg-002",
                    "role": "assistant",
                    "content": "El manejo de errores...",
                    "timestamp": "2026-01-15T10:30:05Z",
                    "metadata": {
                        "type": "research",
                        "sources": ["rust-lang.org", "tokio.rs"],
                        "provider": "gemini"
                    }
                }
            ],
            "metrics": {
                "total_messages": 15,
                "total_tokens": 3500,
                "providers_used": ["gemini", "claude"]
            }
        }
    ]
}
```

### 4.2 Búsqueda en Historial

```bash
# Buscar en historial
[🤖]>/history search "Rust async"

# Resultados:
# 2026-01-15 10:30:00 - Investigar Rust async
# 2026-01-14 15:20:00 - Diferencia async/await
# 2026-01-13 09:10:00 - Ejemplos async

# [Seleccionar: 1]

# Ver contexto de mensaje
# ┌─────────────────────────────────────┐
# │ Investigar Rust async               │
# │                                     │
# │ El manejo de errores en Rust se...   │
# └─────────────────────────────────────┘
```

---

## 5. Knowledge Base

### 5.1 Datos Almacenados

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| **Documentos** | Material aprendido | PDFs, código, docs |
| **Preferencias** | Estilo, tono | Formal, conciso |
| **Contexto** | Proyectos actuales | Rust, microservicios |
| **Correcciones** | Cambios aplicados | "No usar slang" |
| **Feedback** | Ratings implícitos | Helpful? |

### 5.2 Carga de Conocimiento

```
[🤖]> /memory load "Rust async"

# Cargando conocimiento de conversaciones anteriores...

# 1. rust_async_01: "Investiga Rust async"
# 2. rust_async_02: "Ejemplos de código"
# 3. rust_async_03: "Mejor práctica"
# 4. rust_async_04: "Debugging async"

# Contexto cargado (4 intervenciones, 2,400 tokens)

[🤖]> _
```

---

## 6. Aprendizaje y Preferencias

### 6.1 Preferencia de Estilo

```python
class PreferenceLearner:
    def learn(self, interactions: list[Interaction]) -> UserPreferences:
        # Analizar patrones
        return UserPreferences(
            style=StylePreferences(
                length="detailed",        # corto / medio / detallado
                tone="professional",    # amigable / profesional
                structure="headers",     # párrafos / headers / lista
                code_includes=True,      # incluye ejemplos
                explanation_level="deep" # basic / deep
            ),
            topics_of_interest=["rust", "python", "databases"],
            providers_preferred=["gemini"],
            format_response="markdown"
        )
```

### 6.2 Correcciones

```bash
# El usuario corrige una respuesta
[🤖]> "Python es mejor que Java"

# Usuario dice: "No, eso no es correcto"

# El sistema registra:
CORRECTION = {
    "original": "Python es mejor que Java",
    "correction": "Depende del caso de uso...",
    "pattern": "generalizaciones absolutas",
    "learned": "Evitar generalizaciones sin contexto"
}

# En futuras respuestas:
# - Evitar generalizaciones absolutas
# - Añadir "depende del contexto"
```

---

## 7. Gestión de Memoria

### 7.1 Comandos de Memoria

| Comando | Descripción |
|---------|-------------|
| `/memory` | Ver memoria actual |
| `/memory load <topic>` | Cargar tema |
| `/memory clear` | Limpiar contexto |
| `/memory save <nombre>` | Guardar sesión |
| `/memory export` | Exportar a JSON |

### 7.2 Políticas de Retención

| Tipo | Retención |
|------|-----------|
| Conversación actual | Indefinida |
| Códigos ejecutados | 30 días |
| Investigaciones | 90 días |
| Preferencias | Indefinida |
| Feedback | 180 días |

### 7.3 Listas de Exclusión

```python
NEVER_STORE = [
    "api_keys",           # Nunca guardar keys
    "passwords",         # Contraseñas
    "token",             # Tokens de sesión
    "bank",             # Datos bancarios
    "ssn"               # Números de seguro
]

# También matching regex
REDACT_PATTERNS = [
    r"pk-[a-zA-Z0-9]+",  # API keys
    r"sk-[a-zA-Z0-9]+", # Secret keys
    r"\d{4,}"           # Números largos
]
```

---

## 8. Persistencia

### 8.1 Archivos de Memoria

```
~/.agentcloud/
├── memory/
│   ├── context.json      # Contexto actual
│   ├── preferences.json # Preferencias aprendidas
│   ├── corrections.json # Correcciones aplicadas
│   └── feedback.json    # Feedback del usuario
├── history/
│   ├── 2026-01/
│   │   ├── 15.json
│   │   ├── 14.json
│   │   └── 13.json
│   └── 2026-01.md
└── knowledge/
    └── documents/
        └── [documentos indexados]
```

### 8.2 Export/Import

```bash
# Exportar toda la memoria
[🤖]>/memory export my-memory-backup.json

# Importar memoria
[🤖]>/memory import my-memory-backup.json
```

---

## 9. En Terminal

### 9.1 Ver Memoria

```bash
[🤖]>/memory

┌─────────────────────────────────────┐
│ MEMORY ACTIVE                        │
├─────────────────────────────────────┤
│ Session: abc-123                     │
│ Tokens: 2,500 / 100,000            │
│ Mensajes: 15                        │
├─────────────────────────────────────┤
│ CONTEXT:                            │
│ • Modo: programación               │
│ • Provider: gemini                  │
│ • Proyecto: rust-microservices    │
│ • Tema: async/await                │
├─────────────────────────────────────┤
│ LEARNED:                            │
│ • Estilo: detallado                 │
│ • Lenguaje: español                │
│ • Explicaciones: con código         │
└─────────────────────────────────────┘
```

---

## 10. En App

### 10.1 Panel de Memoria

```
┌─────────────────────────────────────┐
│ 🧠 MEMORY                           │
├─────────────────────────────────────┤
│ □ Cargar proyecto        [memory icon]├─────────────────────────────────────┤
│ ○ Cargar preferencias   [preferences] │
│ ○ Cargar historial        [history]    │
├─────────────────────────────────────┤
│ [Clear Context]  [Save State]        │
└─────────────────────────────────────┘
```

### 10.2 Persistencia Visual

```
┌─────────────────────────────────────┐
│ SESIÓN ANTERIOR                       │
├─────────────────────────────────────┤
│ 📁 Landing Page AI         10:30   │
│  └─ Estado: Completo               │
├─────────────────────────────────────┤
│ 📁 Web App                        │
│  └─ Estado: En progreso           │
└─────────────────────────────────────┘

# Al cargar proyecto:
- Estado visual restaurado
- Archivos abiertos recargados
- Preview activo
```

---

## 11. Errores y Soluciones

| Error | Causa | Solución |
|-------|------|----------|
| MEMORY_FULL | Contexto lleno | Reducir mensajes o iniciar nueva sesión |
| IMPORT_FAIL | Formato inválido | Verificar JSON |
| CORRUPT_DATA | archivo corrupto | Usar backup o limpiar |

---

## 12. Metadatos

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Etiquetas**: memory, history, persistence, context