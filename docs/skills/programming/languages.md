# Specific Language Mastery Skill

## 1. Propósito
Conocer los rincones más profundos de cada lenguaje: singularidades, internals, y patrones avanzados únicos.

## 2. Contexto
Esta skill contiene conocimiento específico por lenguaje que no es transferible y requiere experiencia directa.

## 3. Responsabilidades Principales

### 3.1 C - Profundidad Extrema

#### Punteros a Función
```c
typedef int (*callback)(int, int);
int apply(callback fn, int a, int b) {
    return fn(a, b);
}
```

#### setjmp/longjmp
```c
jmp_buf env;
void handler() {
    longjmp(env, 1);  // jump back
}
int main() {
    if (setjmp(env) == 0) {
        // normal execution
    } else {
        // jumped here
    }
}
```

#### Aliasing Rules
- No aliasing de tipos diferentes (strict aliasing).
- `char*` puede alias cualquier tipo.
- `void*` universal.

#### Alineamiento
```c
struct __attribute__((aligned(64))) Aligned { ... };
```

#### VLAs (Variable Length Arrays)
```c
void process(int n) {
    int arr[n];  // VLA, no heap
}
```

#### Custom Allocator
```c
typedef struct Block {
    size_t size;
    struct Block* next;
    char data[];
} Block;
```

### 3.2 C++ - Templates y Más

#### ADL (Argument-Dependent Lookup)
```cpp
namespace ns {
    struct A {};
    void draw(A) {}  // found via ADL
}
ns::A a;
draw(a);  // ADL finds draw
```

#### Template Argument Deduction
```cpp
template<typename T>
void f(T arg);  // T deduced

// Deduction rules: array decays, function decays
```

#### SFINAE
```cpp
template<typename T>
std::enable_if_t<std::is_integral_v<T>> foo() {}
```

#### CRTP (Curiously Recurring Template Pattern)
```cpp
template<typename Derived>
class Base {
public:
    void interface() {
        static_cast<Derived*>(this)->implementation();
    }
};
class D : public Base<D> {
public:
    void implementation() {}
};
```

#### Variadic Templates
```cpp
template<typename... Ts>
void print(Ts... args) {
    ((std::cout << args), ...);
}
```

#### Placement New
```cpp
char* buffer = new char[sizeof(MyClass)];
MyClass* p = new(buffer) MyClass();
p->~MyClass();
delete[] buffer;
```

#### Custom Allocators
```cpp
template<typename T>
struct StackAllocator {
    char* buffer;
    size_t offset;
    T* allocate(size_t n) {
        T* p = (T*)(buffer + offset);
        offset += n * sizeof(T);
        return p;
    }
};
```

### 3.3 Python - Internals

#### GIL y su Impacto
- Solo un thread ejecuta Python bytecode a la vez.
- I/O release GIL, CPU-bound no.
- Multiprocessing para true parallelism.

#### Slots y Metaclases
```python
class Meta(type):
    def __new__(cls, name, bases, ns):
        return super().__new__(cls, name, bases, ns)

class MyClass(metaclass=Meta):
    __slots__ = ['x', 'y']
```

#### Descriptors
```python
class Descriptor:
    def __get__(self, obj, objtype=None):
        return self.value
    def __set__(self, obj, value):
        self.value = value

class C:
    x = Descriptor()
```

#### Generators y yield from
```python
def gen():
    yield from subgen()  # delegate
```

#### asyncio
```python
async def main():
    await asyncio.gather(tasks)
    
# Event loop: callback-based
```

#### C-API
```c
PyObject* PyMyModule_New() {
    return PyModule_Create(&moduledef);
}
```

### 3.4 Java - JVM Profundidad

#### Bytecode y Classloaders
- `invokevirtual`, `invokestatic`, `invokespecial`.
- `aload_0`: load this.
- Bootstrap classloader, extension, app.

#### Genéricos y Type Erasure
```java
List<String> list = new ArrayList<>();
// erased to List at runtime
```

#### JMM (Java Memory Model)
- happens-before relationships.
- Volatile: full fence.
- synchronized: release/acquire.

#### JIT y Tiered Compilation
- C1: client compiler, fast.
- C2: server, optimized.
- OSR: on-stack replacement.

#### GC Tuning
```java
-XX:+UseG1GC
-XX:MaxGCPauseMillis=200
-XX:InitiatingHeapOccupancyPercent=45
```

#### VarHandles
```java
VarHandle handle = VarHandle.compareAndSet;
handle.getAndAdd(arr, index, 5);
```

#### Project Loom (Fibras Virtuales)
```java
Thread.startVirtualThread(() -> {
    // lightweight thread
});
```

#### Panama (FFI)
```java
MemorySegment seg = RuntimeHelper.load("libc.so");
```

### 3.5 Ruby - Modelo de Objetos

#### Eigenclass (Singleton Class)
```ruby
class << obj  # eigenclass
    def new_method
    end
end
```

#### Blocks, Procs, Lambdas
```ruby
proc = proc { |x| x * 2 }
lam = lambda { |x| x * 2 }
->(x) { x * 2 }  # stabby lambda
```

#### method_missing
```ruby
def method_missing(method, *args)
    # dynamic handling
end
```

### 3.6 Rust - Sistema de Traits

#### Lifetime Elision
```rust
fn get_str(s: &str) -> &str { s }
```

#### HRTB (Higher-Rank Trait Bounds)
```rust
fn foo<T>(f: for<'a> Fn(&'a T))
```

#### GATs (Generic Associated Types)
```rust
trait Iterator {
    type Item<'a> where Self: 'a;
}
```

#### Unsafe y sus Invariantes
- No dereference null pointer.
- No use after free.
- No data races.

#### Async y Task States
```rust
enum State<F> {
    Pending(AtomicWaker),
    Ready(Option<F>),
    Gone,
}
```

#### Interior Mutability
```rust
Cell<T>        // T: Copy
RefCell<T>     // runtime borrow
Mutex<T>      // thread-safe
```

### 3.7 Go - Runtime

#### Goroutines y Scheduler
- M:N scheduling.
- Work stealing.
- GOMAXPROCS.

#### Escape Analysis
```go
var x *int
func f() *int {
    i := 5  // escapes to heap
    return &i
}
```

#### Interfaces
```go
type Reader interface {
    Read(p []byte) (n int, err error)
}
```

#### Maps y Slices
- Map: random iteration order.
- Slice: copy-on-write behavior.

#### unsafe Package
```go
func intToBytes(i int) []byte {
    b := make([]byte, 8)
    *(*int)(unsafe.Pointer(&b[0])) = i
    return b
}
```

### 3.8 TypeScript + Node.js

#### Tipos Condicionales
```typescript
type Flatten<T> = T extends Array<infer U> ? U : T;
```

#### Mapped Types
```typescript
type Readonly<T> = {
    readonly [P in keyof T]: T[P]
};
```

#### Narrowing
```typescript
function f(x: string | number) {
    if (typeof x === "string") {
        // x is string
    }
}
```

#### Event Loop
- Phase: timers, pending callbacks, idle, poll, check.
- `process.nextTick()`: before any other phase.

### 3.9 Next.js - Arquitectura

#### Server Components
```tsx
async function Page() {
    const data = await fetchData();
    return <div>{data}</div>;
}
```

#### Server Actions
```tsx
async function action(formData: FormData) {
    'use server'
    await db.insert(formData);
}
```

#### Streaming SSR
```tsx
<Suspense fallback={<Loading />}>
    <SlowComponent />
</Suspense>
```

#### ISR (Incremental Static Regeneration)
```tsx
export const revalidate = 60;
```

## 4. Entradas
- `lenguaje`: target.
- `nivel`: intermediate/advanced/expert.
- `caso`: problema específico.

## 5. Salidas
- `solucion`: código idiomático.
- `explicacion`: por qué funciona.
- `gotchas`: puntos a evitar.

## 6. Criterios de Aceptación
- [ ] Código perfectamente idiomático.
- [ ] Explicación de internals.
- [ ] Conocimiento de gotchas.