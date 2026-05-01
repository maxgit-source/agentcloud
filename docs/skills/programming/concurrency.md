# Concurrency and Advanced Parallelism Skill

## 1. Propósito
Dominar los modelos de concurrencia: hilos nativos vs. verdes, programación lock-free, estructuras concurrentes, y sistemas async/await.

## 2. Contexto
Skill esencial para construir sistemas escalables que maximicen utilización de CPU y manejo eficiente de I/O.

## 3. Responsabilidades Principales

### 3.1 Hilos Nativos vs. Verdes vs. Corrutinas vs. Fibras

| Modelo | Scheduling | Blocking | Switch Cost | Ejemplo |
|--------|------------|----------|-------------|---------|
| Native threads | OS kernel | Yes | ~1μs | pthread |
| Green threads | VM/runtime | No | ~100ns | goroutines early |
| Coroutines | User-space | Suspend | ~10ns | async/await |
| Fibers | User-space | Yes | ~100ns | Fiber in Windows |

- **Native threads**: 1:1 con kernel threads, blocking I/O.
- **Green threads**: M:N, cooperativo, no blocking real.
- **Corrutinas**: suspend/resume, no preemption.
- **Fibras**: like threads but user-space, cooperative.

### 3.2 Modelos de Concurrencia

#### Memoria Compartida
- **Mutex**: exclusión mutua, lock/unlock.
- **Semáforos**: contadores, wait/post.
- **Variables de condición**: wait for predicate.
- **RWLock**: múltiples readers, writers exclusivos.
```cpp
std::mutex m;
std::lock_guard<std::mutex> lock(m);
// critical section
```

#### Paso de Mensajes (CSP)
- **Canales en Go**: `chan T`, send `<-`, receive `<-chan`.
- **Actores en Erlang/Elixir**: mailbox, message processing.
- **Akka**: actores en JVM, supervision trees.
```go
ch := make(chan int)
go func() { ch <- result }()
value := <-ch
```

#### STM (Software Transactional Memory)
- **Transacciones en memoria**: begin, read, write, commit.
- **Retry**: re-ejecutar en conflicto.
- **Implementations**: Clojure refs, Haskell STM.
```clojure
(dosync
  (alter account1 - amount)
  (alter account2 + amount))
```

### 3.3 Lock-Free y Wait-Free

#### Operaciones Atómicas
- **Load/Store**: lectura/escritura atómica.
- **Fetch-and-add**: atomic increment.
- **Compare-and-swap (CAS)**: read-modify-write atómico.
```cpp
std::atomic<int> counter{0};
counter.fetch_add(1, std::memory_order_relaxed);
```

#### Memory Ordering
```cpp
// relaxed: no ordering guarantees
// acquire: reads before not reordered with writes after
// release: writes before not reordered with reads before
// seq_cst: sequential consistency (default)
```
- **Relaxed**: solo atomicidad, no ordering.
- **Acquire**: puedo ver todo lo que el Release wrote.
- **Release**: garantizo que mis writes son visibles para Acquire.
- **Sequentially Consistent**: full ordering (default, más expensive).

#### Lock-Free Data Structures
- **Lock-free queue**: Michael-Scott queue.
- **Lock-free stack**: Treiber stack.
- **Disruptor pattern**: single writer, multiple readers.

### 3.4 Estructuras de Datos Concurrentes

- **Concurrent map**:跳表 locks granularity, lock-free with CAS.
- **Concurrent queue**: MPMC, bounded/unbounded.
- **Work-stealing deque**: Chase-Lev deque, steal from tail.

### 3.5 Async/Await

#### Máquinas de Estado Generadas
- **State machine**: async = estado + await points.
- **Generator**: yield valores sin bloquear.
- **Cancellation**: cooperative cancellation token.
```python
async def fetch_data():
    await asyncio.sleep(1)
    return data
```

#### Context Propagation
- **Coroutine context**: locals, task-local storage.
- **Structured concurrency**: spawn dentro de scope.
```rust
tokio::spawn(async {
    let result = do_work().await;
})
```

#### Event Loops
- **Python asyncio**: single-threaded event loop.
- **Node.js**: libuv event loop, non-blocking I/O.
- **Rust tokio**: multi-threaded runtime.

## 4. Entradas
- `modelo`: shared-memory, actors, STM, async.
- `lenguaje`: target language.
- `constraints`: latency, throughput, scalability.

## 5. Salidas
- `recommendation`: modelo apropiado.
- `implementation`: código ejemplo.
- `tradeoffs`: analysis de la elección.

## 6. Casos de Uso

### 6.1 Go Channels
```go
func worker(jobs <-chan Job, results chan<- Result) {
    for job := range jobs {
        results <- process(job)
    }
}
```

### 6.2 Rust Async
```rust
async fn fetch(url: &str) -> Result<Response> {
    reqwest::get(url).await
}
```

### 6.3 Lock-Free Counter
```cpp
struct LockFreeCounter {
    std::atomic<uint64_t> count{0};
    void increment() {
        count.fetch_add(1, std::memory_order_relaxed);
    }
};
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Deadlock | Lock ordering inconsistent | Lock hierarchy, lock-free |
| Race condition | Non-atomic read-modify-write | CAS, transactions |
| Starvation | Priority inversion | Fair scheduling |
| Livelock | Constant retry | Exponential backoff |

## 8. Criterios de Aceptación
- [ ] Modelo seleccionado con justificación.
- [ ] Código idiomático.
- [ ] Análisis de performance y correctness.