# Performance and Execution Systems Skill

## 1. Propósito
Dominar sistemas de ejecución: JIT/AOT, Interpretación, IRs, optimizaciones, vectorización, caché, e instrumentación.

## 2. Contexto
Fundamental para optimización de rendimiento extremo, profiling, y comprensión de cómo los lenguajes ejecutan código.

## 3. Responsabilidades Principales

### 3.1 Compilation Strategies

| Estrategia | Cuándo | Ejemplo |
|-----------|-------|--------|
| AOT | Pre-compiled | C, C++, Go |
| JIT | Runtime compilation | Java, V8 |
| Interpreted | Execution time | Python, Ruby |
| Hybrid | Both | GraalVM, .NET |

#### JIT vs AOT
- **JIT**: warm-up, speculative optimizations, larger memory.
- **AOT**: startup instant, no warm-up, menos optimización adaptativa.

### 3.2 Intermediate Representations

| IR | Lenguaje | Uso |
|---|--------|-----|
| LLVM IR | C/C++/Rust | Optimización backend |
| Bytecode Java | Java | JVM execution |
| CIL | C#/.NET | CLR execution |
| SSA | Go | Static Single Assignment form |

#### LLVM IR Example
```llvm
define i32 @add(i32 %a, i32 %b) {
    %result = add i32 %a, %b
    ret i32 %result
}
```

### 3.3 JIT Optimizations

- **Inline caching**: replace code at runtime.
- **Speculative optimization**: assume, rollback if wrong.
- **Deoptimization**: V8's -> feedback, JVM's unstable code.
- **Tiered compilation**: fast interpreter → optimized compiled.

### 3.4 Vectorización y SIMD

| Intrínseco | Arquitectura |
|------------|------------|
| `__m256d` | AVX |
| `__m128` | SSE |
| `std::simd` | C++26 |
| ISPC | SPMD compiler |

```cpp
#include <immintrin.h>
__m256d a = _mm256_load_pd(data);
__m256d b = _mm256_add_pd(a, a);  // vectorized add
```

### 3.5 Cache Optimization

#### Data-Oriented Design
- **SoA (Structure of Arrays)**: mejor para SIMD y caché.
- **AoS (Array of Structures)**: mejor para acceso random.
```cpp
// AoS
struct Particle { float x, y, z; };
std::vector<Particle> particles;

// SoA
struct Particles {
    std::vector<float> x, y, z;
};
```

#### Prefetching
```cpp
__builtin_prefetch(ptr, 0, 3);  // prefetch into L1
```

#### Cache Line Alignment
```cpp
alignas(64) char buffer[1024];  // cache-line aligned
```

### 3.6 Instrumentation y Profiling

| Tool | Lenguaje | Uso |
|------|---------|-----|
| perf | Linux | CPU sampling |
| flamegraph | Any | Visualización |
| pprof | Go | CPU/memory profiles |
| V8 Inspector | JS | Chrome devtools |
| eBPF | Kernel | Tracing advanced |

```bash
perf record -g ./program
perf report
```

#### pprof Example
```go
import "runtime/pprof"
pprof.StartCPUProfile()
defer pprof.StopCPUProfile()
```

## 4. Entradas
- `target`: bottleneck identifier.
- `lenguaje`: language.
- `constraint`: latency/throughput.

## 5. Salidas
- `analysis`: bottleneck cause.
- `optimization`: técnica aplicada.
- `benchmark`: before/after.

## 6. Casos de Uso

### 6.1 SIMD Vectorization
```cpp
for (int i = 0; i < n; i += 4) {
    __m128 v = _mm_loadu_ps(&a[i]);
    __m128 result = _mm_mul_ps(v, v);
    _mm_storeu_ps(&out[i], result);
}
```

### 6.2 Data-Oriented Optimization
```cpp
// Avoid this (pointer chasing)
for (auto& p : particles) {
    process(p.neighbor->data);
}

// Prefer this (sequential access)
for (int i = 0; i < n; i++) {
    process(data[i]);
}
```

### 6.3 Prefetch Strategy
```cpp
for (int i = 0; i < n; i++) {
    __builtin_prefetch(&data[i + 16], 0, 3);
    process(data[i]);
}
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Branch misprediction | Random branches | Branchless patterns |
| Cache miss | Pointer chasing | Data-oriented design |
| JIT deoptimization | Type drift | Stable types |

## 8. Criterios de Aceptación
- [ ] Análisis correcto del bottleneck.
- [ ] Optimización apropiada.
- [ ] Benchmark medible.