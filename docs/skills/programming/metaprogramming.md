# Metaprogramming and Code Generation Skill

## 1. Propósito
Dominar generación de código: macros, templates, reflexión, manipulación de AST y bytecode, e introspección runtime.

## 2. Contexto
Skill para crear abstracciones powerful, reducir boilerplate, y generar código optimizado o adaptado a dominio específico.

## 3. Responsabilidades Principales

### 3.1 Macros

#### Macros Higiénicos (Rust)
```rust
macro_rules! vec {
    ($($x:expr),*) => {{
        let mut v = Vec::new();
        $(v.push($x);)*
        v
    }}
}
```
- **Hygiene**: macros no capturan variables del contexto accidentalmente.
- **Captura de patterns**: `$($x:expr),*`.

#### Macros Procedurales (Rust)
```rust
#[ proc_macro]
pub fn my_macro(input: TokenStream) -> TokenStream {
    // transform tokens
}
```
- TokenStream manipulation.
- Derive macros, function-like macros.

#### C Preprocessor
```c
#define MAX(a, b) ((a) > (b) ? (a) : (b))
```
- **Peligros**: doble evaluación, orden de operaciones.
- **Use con precaución**.

### 3.2 Templates C++

#### SFINAE
```cpp
template<typename T>
std::enable_if_t<std::is_integral<T>::value, T>
increment(T val) { return val + 1; }
```

#### Concepts (C++20)
```cpp
template<typename T>
concept Addable = requires(T a, T b) { a + b; };

template<Addable T>
T add(T a, T b) { return a + b; }
```

#### Variadic Templates
```cpp
template<typename... Ts>
void print(Ts... args) {
    ((std::cout << args << ' '), ...);
}
```

### 3.3 Reflexión e Introspección

| Lenguaje | Reflexión |
|---------|----------|
| Java | `Class.getDeclaredMethods()`, annotations |
| Python | `dir()`, `__class__`, `getattr()` |
| Go | limited (reflection package) |

```python
class MyClass:
    def method(self): pass

# Introspección
for name in dir(MyClass):
    if not name.startswith('_'):
        print(name)
```

### 3.4 Anotaciones/Atributos

#### Java Annotations
```java
@Override
public void run() { }

@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
public @interface Cacheable { }
```

#### Rust Attributes
```rust
#[derive(Debug, Clone)]
pub struct Config {
    #[serde(default)]
    pub name: String,
}
```

### 3.5 Manipulación de Bytecode y AST

| Herramienta | Lenguaje | Uso |
|------------|----------|-----|
| ASM | Java | Bytecode manipulation |
| Javassist | Java | Bytecode level transforms |
| Babel | JS | AST transforms |
| Roslyn | C# | Análisis y generación |
| libclang | C/C++ | AST access |

#### Javassist Example
```java
CtClass cc = classPool.get("MyClass");
CtMethod m = cc.getMethod("doWork");
m.insertBefore("System.out.println(\"Before\");");
```

### 3.6 DSLs Internos

#### Builder Pattern
```java
new PersonBuilder()
    .name("John")
    .age(30)
    .build();
```

#### Fluent Interfaces
```java
list.stream()
    .filter(x -> x > 0)
    .map(x -> x * 2)
    .collect(toList());
```

## 4. Entradas
- `dominio`: problema a resolver.
- `lenguaje`: target.
- `tipo_macro`: declarative/procedural.

## 5. Salidas
- `macro_def`: implementación.
- `usage_example`: ejemplos.
- `tradeoffs`: cuándo usar.

## 6. Casos de Uso

### 6.1 Rust Derive Macro
```rust
#[ derive(Serialize, Deserialize)]
pub struct Config { ... }
```

### 6.2 C++ Template Metaprogramming
```cpp
template<int N>
struct Factorial {
    static constexpr int value = N * Factorial<N-1>::value;
};
template<>
struct Factorial<0> {
    static constexpr int value = 1;
};
```

### 6.3 Python AST Generation
```python
code = ast.parse("x + 1")
tree = ast.dump(code)
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Macro infinite loop | Recursive macro sin base case | Verificar termination |
| SFINAE failure | Constraint no satisfecha | Concepts más claros |
| Reflection performance | Introspección costosa | Cache results |

## 8. Criterios de Aceptación
- [ ] Macro correcta e higiénica.
- [ ] Código legible.
- [ ] Trade-offs documentados.