# Types and Abstraction Skill

## 1. Propósito
Dominar sistemas de tipos: polimorfismo paramétrico, subtipado, tipos algebraicos, inferencia, y abstracciones avanzadas.

## 2. Contexto
Fundamental para escribir código correcto, expresivo y reusable. Los tipos son la primera línea de defensa contra bugs.

## 3. Responsabilidades Principales

### 3.1 Tipado Estático vs. Dinámico, Fuerte vs. Débil

| Lenguaje | Estático | Dinámico | Fuerte | Débil |
|---------|----------|----------|--------|-------|
| C | ✓ | | | ✓ |
| Python | | ✓ | ✓ | |
| Ruby | | ✓ | ✓ | |
| TypeScript | ✓ (checked) | ✓ | ✓ | |

- **Static**: tipos en compile-time.
- **Dynamic**: tipos en runtime.
- **Strong**: no hay cast implícito.
- **Weak**: cast automático.

### 3.2 Polimorfismo

#### Paramétrico (Genéricos)
```rust
fn first<T>(list: &[T]) -> Option<&T> {
    list.first()
}
```
```java
<T> T first(List<T> list) {
    return list.get(0);
}
```

#### Subtipo (Herencia)
```java
class Animal { void speak(); }
class Dog extends Animal { void speak() { "woof"; } }
// Dog IS-A Animal (Liskov Substitution)
```

#### Ad-Hoc (Sobrecarga)
```cpp
void print(int);
void print(double);  // overload
void print(string);
```
```rust
trait Printable {
    fn print(&self);
}
// typeclasses
```

### 3.3 Tipos Algebraicos

#### Sum (Tagged Unions)
```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```
```haskell
data Result a b = Success a | Failure b
```

#### Producto (Tuplas, Structs)
```haskell
data Point = Point Int Int  -- product
```

### 3.4 Inferencia de Tipos
- ** Hindley-Milner**: principal type inference.
- **Local type inference**: solo contexto local.
- **Bidirectional type checking**: propagation bidireccional.
```rust
let x = 5;  // infer: i32
let add = |a, b| a + b;  // infer: fn(i32, i32) -> i32
```

### 3.5 Tipos Avanzados

#### Higher-Kinded Types (HKT)
```haskell
class Functor f where
    fmap :: (a -> b) -> f a -> f b
```
(Kind: `* -> *`)

#### Tipos Dependientes
```idris
vect : Nat -> Type -> Type
vect Z a = ()
vect (S n) a = (a, vect n a)

take : (n : Nat) -> vect (n + m) a -> vect n a
```
( Tipo depende de valor)

#### Tipos Opaque/Fantom
```rust
pub struct PrivateState(_);  // opaque
```
(Internal no exposed)

#### Varianza
```java
List<Dog> -> List<Animal>  // covariant in output
Consumer<Animal> -> Consumer<Dog>  // contravariant in input
```

### 3.6 Type Erasure vs. Reification

| Lenguaje | Approach |
|----------|----------|
| Java | Erasure (generics erased at runtime) |
| C# | Reification (generics preserved) |
| Rust | Monomorphization (specialization at compile) |
| C++ | Monomorphization |

## 4. Entradas
- `dominio`: problema a modelar.
- `lenguaje`: target language.
- `nivel`: basic/advanced/expert.

## 5. Salidas
- `type_design`: schema de tipos.
- `implementation`: código.
- `tradeoffs`: justificación.

## 6. Casos de Uso

### 6.1 Result Type
```rust
fn parse(s: &str) -> Result<i32, ParseError> {
    s.parse().map_err(|_| ParseError)
}
```

### 6.2 State Machine como Tipo
```rust
enum State {
    Idle,
    Loading,
    Loaded(Data),
    Error(Error),
}
```

### 6.3 Dependent Types Simulado
```typescript
type Length<T extends string[]> = T['length'];
type Exactly3 = Length<['a', 'b', 'c']>;  // 3
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Type inference cycle | Tipos mutuamente recursivos | Anotación explícita |
| Generic constraint | T too general | Bounds específicos |
| Variance violation | Covariant in wrong position | Invariant |

## 8. Criterios de Aceptación
- [ ] Diseño de tipos correcto.
- [ ] Inferencia cuando es posible.
- [ ] Explicación de trade-offs.