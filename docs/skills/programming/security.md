# Security, Errors and Correctness Skill

## 1. Propósito
Dominar estrategias de manejo de errores: jerarquías de excepciones vs. tipos Result, undefined behavior, análisis estático avanzado, y diseño por contrato.

## 2. Contexto
Fundamental para escritura de código correcto, seguro y mantenible.错误的处理方式是代码质量的标志。

## 3. Responsabilidades Principales

### 3.1 Jerarquías de Errores

| Enfoque | Lenguaje | Uso |
|--------|---------|-----|
| Excepciones | Java, C++, Python | throw/catch |
| Result types | Rust, Go | Result<T, E>, error |
| Códigos error | C | return codes |
| Union types | Haskell | Either a b |

```rust
fn read() -> Result<Data, IoError> {
    std::fs::read("file")
        .map_err(|e| IoError::from(e))
}

fn process() -> Option<T> {
    // returns None on failure
}
```

```go
func read() (Data, error) {
    data, err := os.ReadFile("file")
    if err != nil {
        return nil, err
    }
    return data, nil
}
```

### 3.2 Undefined Behavior (C/C++)

| UB | Descripción | Peligro |
|----|------------|--------|
| Buffer overflow | Escribir fuera de bounds | Exploit |
| Dangling pointer | Usar después de free | Crash/exploit |
| Strict aliasing violation | Puntero a tipo diferente | Optimización inesperada |
| Integer overflow | Overflow en signed | Predictibilidad |
| Use after free | Acceder memoria liberada | Exploit |

```c
// Buffer overflow
char buf[10];
strcpy(buf, "this is longer than 10");  // UB!

// Dangling pointer
int* p = malloc(sizeof(int));
free(p);
printf("%d", *p);  // UB! use after free
```

### 3.3 Análisis Estático Avanzado

| Tool | Lenguaje | Detecta |
|------|---------|---------|
| MIRI | Rust | UB en unsafe |
| UBSan | C/C++ | Undefined behavior |
| TSAN | C++/Go | Data races |
| ASAN | C/C++/Rust | Memory errors |
| Valgrind | C | Memory leaks |

```bash
# Rust
cargo +nightly miri run

# C++
g++ -fsanitize=undefined -fsanitize=address -g code.cpp
./a.out
```

### 3.4 Seguridad y Protección

#### Borrado Seguro de Memoria
```c
#include <string.h>
void secure_zero(void* s, size_t n) {
    volatile unsigned char* p = s;
    while (n--) *p++ = 0;
}
```

#### Protección de Secretos
```rust
// No mostrar en logs
struct Password { data: SecureString }

// Constant-time comparison
fn constant_time_eq(a: &str, b: &str) -> bool {
    a.as_bytes().iter()
        .zip(b.as_bytes())
        .fold(0, |acc, (x, y)| acc | (x ^ y)) == 0
}
```

#### Timing Attack Prevention
```go
// Constant time comparison
func ConstantTimeCompare(a, b []byte) bool {
    if len(a) != len(b) {
        return false
    }
    var result byte
    for i := range a {
        result |= a[i] ^ b[i]
    }
    return result == 0
}
```

### 3.5 Diseño por Contrato

```c
// Contract conditions
void push(Stack* s, Item item)
//@ requires s->capacity > s->size;
//@ ensures s->size == old(s->size) + 1;

int pop(Stack* s)
//@ requires s->size > 0;
//@ ensures \result == s->items[s->size - 1];
```

#### Runtime Assertions
```rust
fn divide(a: f64, b: f64) -> f64 {
    debug_assert!(b != 0.0, "division by zero");
    a / b
}
```

## 4. Entradas
- `error_strategy`: exceptions/result/error codes.
- `safety_level`: basic/paranoid.
- `contract`: pre/post/invariants.

## 5. Salidas
- `error_design`: jerarquía de errores.
- `implementation`: código con контраtos.
- `analysis`: UB risks identificados.

## 6. Casos de Uso

### 6.1 Error Chain en Rust
```rust
fn read_config() -> Result<Config, ConfigError> {
    let content = fs::read_to_string("config.toml")
        .map_err(|e| ConfigError::Io(e))?;
    let config: Config = toml::from_str(&content)
        .map_err(|e| ConfigError::Parse(e))?;
    Ok(config)
}
```

### 6.2 Exception Hierarchy
```python
class AppError(Exception):
    pass

class ConfigError(AppError):
    pass

class ValidationError(AppError):
    pass
```

### 6.3 Contract en C
```c
int binary_search(int* arr, int n, int target)
//@requires arr != NULL && n > 0
//@ensures \result >= -1 && \result < n
{
    // search implementation
}
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Swallowed exception | catch vacío | Logging mínimo |
| Exception safety | Throw en destructor | No-throw guarantee |
| Integer wrap | Overflow behavior | Check overflow |

## 8. Criterios de Aceptación
- [ ] Estrategia de error coherente.
- [ ] Sin UB en unsafe code.
- [ ] Contratos documentados y verificados.