# Terminal de AgentCloud - Documentación Completa

## 1. Propósito

La Terminal de AgentCloud es una interface de línea de comandos (CLI) diseñada para tareas avanzadas de programación, investigación profunda y productividad lógica. Proporciona un entorno interactivo donde el usuario puede escribir código, analizar sistemas, investigar temas complejos y ejecutar tareas de desarrollo sin la sobrecarga visual de una interfaz gráfica.

## 2. Características Principales

### 2.1 Modo Interactivo

```
$ agentcloud

╔═══════════════════════════════════════════════════════════════╗
║           🤖 AgentCloud Terminal v1.0.0                ║
║           Programación Avanzada e Investigación            ║
╚═══════════════════════════════════════════════════════════════╝

[🤖]> _
```

### 2.2 Comandos Básicos

| Comando | Descripción |
|--------|------------|
| `/help` | Mostrar ayuda |
| `/clear` | Limpiar pantalla |
| `/exit` | Salir |
| `/new` | Nueva sesión |
| `/load <archivo>` | Cargar archivo |
| `/save <archivo>` | Guardar respuesta |
| `/history` | Ver historial |
| `/provider` | Cambiar provider |
| `/model` | Cambiar modelo |

### 2.3 Atajos de Teclado

| Atajo | Descripción |
|-------|------------|
| `Ctrl+C` | Cancelar |
| `Ctrl+L` | Limpiar |
| `Ctrl+S` | Guardar sesión |
| `Ctrl+R` | Buscar en historial |
| `Tab` | Autocompletar |
| `↑/↓` | Navegar historial |

---

## 3. Modos de Operación

### 3.1 Modo Chat

```
[🤖]> Investiga las mejores prácticas de Rust para manejo de errores

# Investigando...

┌─────────────────────────────────────────────────────────────┐
│ RESULTADO                                              │
├────────────────────────────────────────────────────── │
│ El manejo de errores en Rust se basa en el principio      │
│ "fail fast" y utiliza el tipo Result<T, E> para       │
│ manejo explícito. Las prácticas incluyen:             │
│                                                      │
│ 1. Usar ? para propagate errores                 │
│ 2. Crear tipos de error personalizados              │
│ 3. Evitar panic! en código de producción         │
│ 4. Usar thiserror y anyhow para simplificación        │
└─────────────────────────────────────────────────────────────┘

[🤖]> _
```

### 3.2 Modo Código

```bash
[🤖]>/code rust

# Escribe código (presiona Ctrl+D para ejecutar)

fn main() {
    let numbers = vec![1, 2, 3, 4, 5];
    let sum: i32 = numbers.iter().sum();
    println!("Sum: {}", sum);
}

# Ejecutando...
Sum: 15

[🤖]>/code
```

### 3.3 Modo Debug

```bash
[🤖]>/debug rust --trace-memory

# Analizando uso de memoria...
# Punto de fuga detectado en línea 42:

42 | let data = Box::new(HeavyStruct::new());
43 | // Sin liberar
44 | process(data);
45 | // Memory leak: data nunca liberado

# Sugerencia: Usar std::mem::drop o implementar Drop trait

[🤖]>/debug
```

### 3.4 Modo Investigación

```bash
[🤖]>/research "Patrones arquitectónicos para microservicios"

# Fase 1: Búsqueda inicial (3 fuentes)
# Fase 2: Extracción de contenido  
# Fase 3: Análisis
# Fase 4: Síntesis

┌─────────────────────────────────────────────────────────────┐
│ RESEARCH COMPLETO                                          │
├────────────────────────────────────────────────────── │
│ TEMA: Patrones arquitectónicos para microservicios           │
├────────────────────────────────────────────────────── │
│ FUENTES:                                               │
│ • "Building Microservices" by Sam Newman               │
│ • "Microservices Patterns" by Chris Richardson        │
│ • Martin Fowler Blog                                        │
├────────────────────────────────────────────────────── │
│ PATRONES CLAVE:                                         │
│ 1. Service Discovery                               │
│ 2. API Gateway                                    │
│ 3. Circuit Breaker                               │
│ 4. Event Sourcing                                 │
│ 5. CQRS                                           │
└─────────────────────────────────────────────────────────────┘

[🤖]>/research
```

---

## 4. Comandos Avanzados

### 4.1 Comandos de Programación

| Comando | Descripción | Ejemplo |
|---------|------------|--------|
| `/code <lang>` | Modo código | `/code python` |
| `/lint` | Analizar código | `/lint` |
| `/fix` | Corregir errores | `/fix` |
| `/explain` | Explicar código | `/explain` |
| `/test` | Generar tests | `/test my_func` |
| `/refactor` | Refactorizar | `/refactor legacy` |

### 4.2 Comandos de Investigación

| Comando | Descripción | Ejemplo |
|---------|------------|--------|
| `/research` | Investigar tema | `/research "topic"` |
| `/web` | Buscar web | `/web "query"` |
| `/docs` | Buscar docs | `/docs "library"` |
| `/read` | Leer archivo | `/read file.rs` |

### 4.3 Comandos de Sesión

| Comando | Descripción |
|---------|------------|
| `/session` | Info de sesión |
| `/export` | Exportar sesión |
| `/import` | Importar sesión |
| `/memory` | Ver memoria |

---

## 5. Configuración de Terminal

### 5.1 Temas

```json
// ~/.agentcloud/config.json
{
    "terminal": {
        "theme": "dark",  // "dark" | "light" | "matrix"
        "font": "JetBrains Mono",
        "font_size": 14,
        "syntax_highlighting": true,
        "animations": false
    }
}
```

### 5.2 Temas Disponibles

**Dark (Por defecto)**:
```
┌─────────────────────────────────────────────────────────────┐
│  ██████╗  █████╗  ██████╗  ═╣ Terminal     │
│ ═╣ ██╔══╝ ╚██╔╝ ██╔══╝ ██╔╝               │
│  ██████╗  █████╗  █████╗  ═╣            │
│ ═╣ ██╔══╝  ═╣                       │
└─────────────────────────────────────────────────────────────┘
```

**Matrix**:
```
┌────��────────────────────────────────────────────────────────┐
│ █▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀█  Terminal     █▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀█ │
│ █ System █  █ 2026-01-15 14:30 █  █               │
│  01:01:01  01:01:01  01:01:01  01:01:01           │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Uso con Proveedores de IA

### 6.1 Selección de Provider

```bash
# Ver proveedores disponibles
[🤖]>/providers

┌─────────────────────────────────────────────────────────────┐
│ PROVEEDORES DISPONIBLES                                │
├────────────────────────────────────────────────────── │
│ ✓ gemini    (gemini-2.0-flash)  [DEFAULT]           │
│ ✓ openai   (gpt-4o)                    ✓          │
│ ✓ claude   (claude-3-5-sonnet)        ✓          │
│ ✓ kimi    (moonshot-v1-8k)           ✓          │
└─────────────────────────────────────────────────────────────┘

# Cambiar provider
[🤖]>/provider claude

# Ahora usando: claude-3-5-sonnet

[🤖]>_
```

### 6.2 Modelos Disponibles

| Provider | Modelos |
|-----------|---------|
| **Gemini** | gemini-2.0-flash, gemini-2.0-pro, gemini-1.5-pro |
| **OpenAI** | o1, o1-mini, gpt-4o, gpt-4o-mini |
| **Claude** | claude-3-opus, claude-3-5-sonnet, claude-3-haiku |
| **Kimi** | moonshot-v1-8k, moonshot-v1-32k |

---

## 7. Integración con Herramientas

### 7.1 Git

```bash
[🤖]> Revisa los cambios en el último commit

# Ejecutando git show --stat HEAD

commit abc123def456789 (HEAD -> main)
Author: Dev <dev@example.com>
Date: Mon Jan 15 2026

    Add new feature
    
 src/main.rs |  10 ++++++-
 src/lib.rs |   5 +++++
 2 files changed, 15 insertions(+)
```

### 7.2 Compilación y Ejecución

```bash
[🤖]> Ejecuta el proyecto en modo debug

# Compilando...
# Ejecutando...
# Debug mode: memory leak detection enabled

Running target/debug/myapp
Hello, AgentCloud!

# Execution time: 150ms
# Memory: 2.5MB
# Exit code: 0

[🤖]>_
```

### 7.3 Testing

```bash
[🤖]> Genera tests para src/utils.rs

# Generando tests...
# ✓ Test: test_parse_date_valid
# ✓ Test: test_parse_date_invalid  
# ✓ Test: test_date_formats
# saved to src/utils_test.rs

[🤖]>_
```

---

## 8. Memoria en Terminal

### 8.1 Comandos de Memoria

```bash
# Ver memoria
[🤖]>/memory

┌─────────────────────────────────────────────────────────────┐
│ MEMORIA DE SESIÓN                                        │
├────────────────────────────────────────────────────── │
│ Última sesión: 2026-01-15 14:30                     │
│ Tokens en contexto: 2,500 / 100,000                  │
│ Mensajes en historial: 25                           │
├────────────────────────────────────────────────────── │
│ CONTEXTUAL INFO:                                      │
│ • Proyecto: microservice-arch                        │
│ • Lenguaje: Rust                                   │
│ • Provider: gemini                                 │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Persistencia

```
Las conversaciones se guardan automáticamente:
~/.agentcloud/history/2026-01-15.json
```

---

## 9. Errores Comunes

| Error | Causa | Solución |
|-------|------|----------|
| NO_API_KEY | Sin API key configurada | Configurar en `~/.agentcloud/config.json` |
| PROVIDER_ERROR | Provider no disponible | Usar `/provider` para cambiar |
| RATE_LIMIT | Cuota agotada | Esperar o cambiar provider |
| TIMEOUT | Request muy largo | Usar modelo más rápido |

---

## 10. Salida de Formato

### 10.1 Modo Verbose

```bash
[🤖]> /verbose on

[🤖]> Explain async Rust

# Thinking...
# Searching documentation...
# Analyzing code patterns...
# Generating response...

async/await en Rust permite escribir código asíncrono no bloqueante.
Se usa principalmente para I/O bound operations.

# Sources: rust-lang.org, tokio.rs
# Confidence: 95%

[🤖]> /verbose off
```

### 10.2 Modo Quiet

```bash
[🤖]> /quiet on

async/await en Rust permite escribir código asíncrono no bloqueante.
Se usa principalmente para I/O bound operations.

[🤖]>
```

---

## 11. Metadatos

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: prompt-toolkit, pygments
- **Tags**: terminal, cli, programming, research