# Memory and Resource Management Skill

## 1. Propósito
Dominar los modelos de memoria desde gestión manual hasta recolección automática, incluyendo propiedades de lenguajes, algoritmos de GC, detección de fugas y optimización de memoria.

## 2. Contexto
Esta skill es fundamental para escribir código de alto rendimiento y entender las abstracciones de memoria en diferentes lenguajes de programación.

## 3. Responsabilidades Principales

### 3.1 Propiedad, Préstamo y Lifetimes (Rust)
- **Ownership model**:
  - Cada valor tiene un único owner.
  - Transferencia de ownership = move semantics.
  - Borrowing: references mutables (`&mut`) e inmutables (`&`).
  - lifetimes: `'a`, `'static`, bounds en generics.
- **HRTB (Higher-Rank Trait Bounds)**:
  - `for<'a>` para polimorfismo de lifetime.
  - GATs (Generic Associated Types) con lifetimes.
- **Reglas de borrow checker**:
  - Solo una mutable O muchas inmutables a la vez.
  - Referencias no outlive al refered.
  - Datos inmutables pueden tener múltiples readers.

### 3.2 RAII y Semántica de Movimiento (C++)
- **RAII (Resource Acquisition Is Initialization)**:
  - Constructores acquires recurso.
  - Destructores release automatizado.
  - Smart pointers: `unique_ptr`, `shared_ptr`, `weak_ptr`.
- **Move semantics**:
  - `std::move` para transferencia de ownership.
  - Move constructors y move assignment.
  - Rvalue references `T&&`.
  - Perfect forwarding con `std::forward`.

### 3.3 Algoritmos de Recolección de Basura
- **Mark and Sweep**:
  - Fase Mark: marcar objetos alcanzables desde roots.
  - Fase Sweep: reclaim memoria de objetos no marcados.
  - Problema: fragmentación, pause durante sweep.
- **Generational GC**:
  - Hypothesis: la mayoría de objetos muere joven.
  - young generation (Eden + Survivor spaces).
  - old generation para objetos de larga vida.
  - Minor y major collections.
- **Compactación**:
  - Moving objects para eliminar fragmentación.
  - compaction en old generation (G1, ZGC).
- **GC Algorithms modernos**:
  - **G1 (Garbage First)**: region-based, predictable pauses.
  - **Shenandoah**: pauseless con Brooks pointers.
  - **ZGC**: pauseless, coloring algorithm, scaling a terabytes.

### 3.4 Gestión Manual de Memoria (C)
- **malloc/free**:
  - `malloc`, `calloc`, `realloc`, `free`.
  - Overhead de metadata por bloque.
  - Fragmentación interna y externa.
- **Arenas**:
  - Bump allocator para muchos pequeños objetos.
  - Pre-allocar gran bloque, subdividir.
  - Reset de arena para batch de allocations.
- **Custom Allocators**:
  - Pool allocators para objetos del mismo tamaño.
  - Slab allocators para caches de objetos.
  - Stack allocator para memoria de corto alcance.
- **Alineación y Padding**:
  - `alignas`, `aligned_alloc`.
  - Alineación por defecto (8 bytes en x64).
  - Cache line alignment para concurrencia.

### 3.5 Fugas de Memoria y Detección
- **Valgrind (Memcheck)**:
  - Detecta use-after-free, invalid free.
  - Uninitialized values usage.
  - Memory leaks.
- **AddressSanitizer (ASAN)**:
  - Instrumentación en compilación.
  - Detección de out-of-bounds, use-after-free.
  - Faster que Valgrind.
- **LeakSanitizer (LSAN)**:
  - Parte de ASAN.
  - Reporte de leaks al exit.
  - Leak sanitizer para suppression.

### 3.6 Modelo de Memoria de Lenguajes
- **Java Memory Model**:
  - Heap: Eden, Survivor, Old Gen, Metaspace.
  - Stack por thread.
  - Off-heap para native memory.
  - happens-before relationships para sincronización.
- **C++ Memory Model**:
  - Sequential consistency por defecto.
  - Memory ordering: relaxed, acquire, release.
  - Atomics para sincronización sin locks.
  - Acquire/release semantics.

## 4. Entradas Esperadas
- `lenguaje` (target language).
- `caso_uso` (performance, safety, embedded).
- `constraints` (latencia, memoria disponible).

## 5. Salidas Esperadas
- `analisis`: modelo de memoria recomendado.
- `implementacion`: código ejemplo o patrón.
- `optimizacion`: técnicas aplicables.

## 6. Casos de Uso

### 6.1 Rust con Datos Prestados
```rust
fn longest<'a>(s1: &'a str, s2: &'a str) -> &'a str {
    if s1.len() > s2.len() { s1 } else { s2 }
}
```

### 6.2 C++ Smart Pointers
```cpp
auto ptr = std::make_unique<Resource>();
auto shared = std::make_shared<Resource>();
```

### 6.3 Java GC Tuning
```java
-XX:+UseG1GC -XX:MaxGCPauseMillis=200 -XX:InitiatingHeapOccupancyPercent=45
```

### 6.4 C Custom Allocator
```c
void* arena_alloc(Arena* a, size_t size, size_t align) {
    // bump pointer allocation
}
```

## 7. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Memory leak | No free en C, cyclic refs en GC'd | Usar RAII, weak refs |
| Use-after-free | Dangling pointer | Use-after-free detectors |
| Buffer overflow | Off-by-one, wrong size | ASAN, bounds checking |
| GC pauses | GC no optimizado | Tune GC, incremental |

## 8. Criterios de Aceptación
- [ ] Recomendación de modelo según caso de uso.
- [ ] Código idiomático para el lenguaje.
- [ ] Explicación de trade-offs.