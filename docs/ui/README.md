# UI de AgentCloud - Documentación Integral

## 1. Visión General

### 1.1 Propósito

AgentCloud se presenta a través de dos interfaces de usuario complementarias, cada una diseñada para maximizar la productividad en diferentes contextos de uso:

1. **Terminal**: Interface de línea de comandos para tareas avanzadas de programación e investigación.
2. **App**: Interface gráfica para desarrollo web visual, creación de apps y experiencias inmersivas.

Ambas interfaces comparten el mismo núcleo cognitivo del agente, memoria persistente y capacidad de aprendizaje continuo.

### 1.2 Arquitectura de Interfaces

```
┌─────────────────────────────────────────────────────────────────┐
│                    AGENT CORE (Compartido)                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  • Proveedores de IA (Gemini, OpenAI, Claude, Kimi)      │    │
│  │  • Knowledge Base                                     │    │
│  │  • Simula (Datos Sintéticos)                          │    │
│  │  • Continuous Learning                              │    │
│  │  • Memory & Historial                              │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                    │                              │
      ┌──────────────┴──────────────┐    ┌───────────────┴───────────────┐
      │          TERMINAL           │    │           APP              │
      │   ┌──────────────────┐   │    │   ┌────────────────┐      │
      │   │ CLI Interactivo  │   │    │   │ Web Renderer │      │
      │   │ Programación   │   │    │   │ DesidInf     │      │
      │   │ Investigación │   │    │   │ App Builder  │      │
      │   │ Debugging     │   │    │   │ Workflows   │      │
      │   └──────────────────┘   │    │   └────────────────┘      │
      └───────────────────────────┘    └──────────────────────────┘
```

---

## 2. Comparativa de Interfaces

| Característica | Terminal | App |
|----------------|----------|-----|
| **Uso Principal** | Programación, lógica, investigación | Desarrollo web, apps, experiencia visual |
| **Interfaz** | Texto/CLI | Gráfica/Web |
| **Output** | Código, logs, análisis | UI animado, visual, interactivo |
| **Entrada** | Comandos, código | Comandos, archivos, imágenes |
| **Memoria** | Persistente entre sesiones | Persistente con estado visual |
| **DesidInf** | No disponible | ✓ Disponible |
| **Web Preview** | No disponible | ✓ Preview en vivo |

---

## 3. Características Compartidas

### 3.1 Memoria e Historial

Ambas interfaces mantienen:
- **Memoria de sesión**: Contexto actual de la conversación.
- **Historial**: Registro de interacciones previas.
- **Preferencias**: Estilo y comportamientos aprendidos.
- **Informaciónlearned**: Conocimiento acumulado.

### 3.2 Proveedores de IA

Acceso a los mismos cerebros de IA:
- **Gemini**: Código, multimodal, rápido.
- **OpenAI**: General, herramientas.
- **Claude**: Análisis profundo, contexto largo.
- **Kimi**: Eficiencia multilingual.

### 3.3 Autenticación

Ambas interfaces comparten sistema de autenticación:
```python
# Configuración global en ~/.agentcloud/config.json
{
    "providers": {
        "gemini": {"api_key": "..."},
        "openai": {"api_key": "..."},
        "claude": {"api_key": "..."},
        "kimi": {"api_key": "..."}
    },
    "defaults": {
        "provider": "gemini",
        "model": "gemini-2.0-flash"
    }
}
```

---

## 4. Flujo de Trabajo General

### 4.1 Inicio de Sesión

```
┌─────────────────────────────────────────────────────────────┐
│                   INICIO DE SESIÓN                       │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. Cargar configuración (~/.agentcloud/config.json)     │
│ 2. Conectar a Knowledge Base                       │
│ 3. Cargar historial de usuario                    │
│ 4. Cargar preferencias aprendidas               │
│ 5. Inicializar proveedor principal              │
└─────────────────────────────────────────────────────────────┘
                        │
              ┌───────────┴───────────┐
              ▼                           ▼
        ┌──────────┐          ┌──────────┐
        │ TERMINAL │          │   APP   │
        └──────────┘          └──────────┘
```

### 4.2 Ejecución de Comandos

```
USER INPUT
     │
     ▼
┌────────────────────────────────┐
│   PARSE COMMAND                 │
│   (Detectar tipo de acción)       │
└────────────────────────────────┘
     │
     ├──► Programación/Investigación ──► TERMINAL
     │
     ├──► Desarrollo Web/App ────────► APP
     │
     └──► DesidInf Generation ───────► DESIDINF
```

---

## 5. Configuración Global

### 5.1 Archivo de Configuración

```json
// ~/.agentcloud/config.json
{
    "version": "1.0.0",
    
    // Proveedores de IA
    "providers": {
        "gemini": {
            "api_key": "${GEMINI_API_KEY}",
            "default_model": "gemini-2.0-flash"
        },
        "openai": {
            "api_key": "${OPENAI_API_KEY}",
            "default_model": "gpt-4o"
        },
        "claude": {
            "api_key": "${ANTHROPIC_API_KEY}",
            "default_model": "claude-3-5-sonnet-20241022"
        }
    },
    
    // Configuración de memoria
    "memory": {
        "max_history": 1000,
        "max_context_tokens": 100000,
        "persist_after_seconds": 300
    },
    
    // Terminal
    "terminal": {
        "theme": "dark",
        "font": "monospace",
        "syntax_highlighting": true
    },
    
    // App
    "app": {
        "preview_port": 3000,
        "auto_open_browser": true,
        "animations_enabled": true
    },
    
    // Integraciones
    "integrations": {
        "nano_banana": {
            "enabled": true,
            "api_key": "${NANO_API_KEY}"
        },
        "image_generation": {
            "enabled": true
        }
    }
}
```

### 5.2 Variables de Entorno

| Variable | Descripción |
|----------|-------------|
| `AGENTCLOUD_API_KEY` | API key maestra |
| `GEMINI_API_KEY` | Google's Gemini |
| `OPENAI_API_KEY` | OpenAI |
| `ANTHROPIC_API_KEY` | Anthropic (Claude) |
| `NANO_API_KEY` | Nano Bananas |
| `AGENTCLOUD_CONFIG` | Ruta a config alternativa |

---

## 6. Estructura de Archivos

### 6.1 Directorio de Configuración

```
~/.agentcloud/
├── config.json          # Configuración principal
├── history/           # Historial de conversaciones
│   └── 2026-01/    # Por mes/año
├── knowledge/        # Base de conocimiento
├── memory/           # Memoria persistente
└── cache/          # Cache de inferencias
```

### 6.2 Archivo de Historial

```json
// ~/.agentcloud/history/2026-01-15.json
{
    "date": "2026-01-15",
    "sessions": [
        {
            "session_id": "abc-123",
            "interface": "terminal",
            "messages": [
                {
                    "role": "user",
                    "content": "Investiga Rust async",
                    "timestamp": "2026-01-15T10:30:00Z"
                },
                {
                    "role": "assistant", 
                    "content": "...",
                    "timestamp": "2026-01-15T10:30:05Z"
                }
            ]
        }
    ]
}
```

---

## 7. Modo de Uso

### 7.1 Cuándo Usar Terminal

- Programación avanzada (código complejo, debug).
- Investigación profunda y análisis.
- Tareas que requieren precisión textual.
- Integración con herramientas de CLI.
- Cuando se necesita output estructurado.

### 7.2 Cuándo Usar App

- Desarrollo web visual.
- Creación de interfaces de usuario.
- Diseño de experiencias interactivas.
- Prototipado rápido.
- Demo o presentación visual.
- Creación de apps completas.

### 7.3 Transición Entre Interfaces

```
#Desde Terminal
> /open app
Abre la App con el contexto actual

#Desde App  
> /terminal
Abre la Terminal con el contexto actual
```

---

## 8. Requisitos del Sistema

### 8.1 Requisitos Mínimos

| Componente | Terminal | App |
|-----------|----------|-----|
| Python | 3.10+ | 3.10+ |
| RAM | 2GB | 4GB |
| Navegador | - | Moderno (Chrome 90+) |
| Internet | Para API keys | Para API keys |

### 8.2 Dependencias

```bash
#安装
pip install agentcloud

# Actualizar
agentcloud update
```

---

## 9. Autenticación y Seguridad

### 9.1 API Keys

Las API keys se almacenan en:
- Variables de entorno (preferido).
- Archivo de configuración (encriptado).
- Passman/Dotenv.

### 9.2 Seguridad

```python
# Las API keys nunca se exponen en logs
# El código fuente no las contiene
# Se propagan solo a proveedores de IA
```

---

## 10. Referencias

- [Terminal](./terminal.md)
- [App](./app.md)
- [DesidInf](./desidinf.md)
- [Memoria e Historial](./memory.md)
- [Integraciones](./integrations.md)
- [Arquitectura UI](./architecture.md)
- [Workflows](./workflows.md)
- [Design System](./design-system.md)
- [Mobile Runtime](./mobile-runtime.md)
