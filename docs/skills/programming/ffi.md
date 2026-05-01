# FFI and Interoperability Skill

## 1. Propósito
Dominar interoperabilidad entre lenguajes: calling conventions, marshalling, ownership, vinculación, y integración multi-lenguaje.

## 2. Contexto
Esencial para sistemas políglotas y aprovechar librerías de otros lenguajes.

## 3. Responsabilidades Principales

### 3.1 Calling Conventions

| Arquitectura | Convention | Stack/Register |
|--------------|------------|----------------|
| x86-64 Linux | System V AMD64 ABI | RDI, RSI, RDX, RCX, R8, R9 |
| x86-64 Windows | Microsoft x64 ABI | RCX, RDX, R8, R9 |
| ARM64 | AAPCS | X0-X7 |
| 32-bit x86 | cdecl, stdcall | Stack |

- **cdecl**: caller cleans stack.
- **stdcall**: callee cleans stack.
- **System V AMD64**: Linux/macOS standard.

### 3.2 Marshalling de Datos

#### Primitive Types
| C Type | Rust | Python | Go |
|--------|------|--------|-----|
| `int` | `c_int` | `c_int` | `int` |
| `char*` | `*const c_char` | `c_char_p` | `*C.char` |
| `void*` | `*mut c_void` | `c_void_p` | `unsafe.Pointer` |

#### Complex Types
- **Structs**: layout guarantee, padding.
- **Arrays**: contiguous memory.
- **Pointers**: NULL checking.

### 3.3 Ownership a través de FFI

- **Transfer ownership**: quien libera memoria.
- **Borrowed refs**: lifetime management.
- **RAII wrapping**: smart pointers que llaman free.

```rust
// Rust owned pointer
Box::into_raw(box)  // give to C
Box::from_raw(ptr)  // reclaim from C

// PyO3: Python owns, Rust borrow
#[pyfunction]
fn process(data: &PyBytes) -> PyResult<...> {
    // data borrowed from Python
}
```

### 3.4 Vinculación Dinámica y Estática

- **Static linking**: link at compile time.
- **Dynamic linking**: load at runtime (`dlopen`).
- **Symbols**: exported/imported functions.
- **Visibility**: hidden, protected, default.

```c
// Dynamic loading
void *handle = dlopen("./lib.so", RTLD_NOW);
void (*fn)() = dlsym(handle, "function");
fn();
dlclose(handle);
```

### 3.5 Integración Multi-Lenguaje

#### Python + Rust (PyO3)
```rust
#[pyfunction]
fn add(a: i32, b: i32) -> i32 {
    a + b
}

#[pymodule]
fn mymodule(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(add, _py)?)?;
    Ok(())
}
```

#### Go + C (cgo)
```go
/*
#include <stdlib.h>
int add(int a, int b);
*/
import "C"

func add(a, b int) int {
    return int(C.add(C.int(a), C.int(b)))
}
```

#### Node.js Native Addons
```cpp
NAN_METHOD(Add) {
    info.GetReturnValue().Set(
        info[0]->Int32Value() + info[1]->Int32Value()
    );
}
```

### 3.6 Punteros Opacos

- **Opaque pointers**: C handles, no se ve contenido.
- **Handle tables**: map integer → pointer.
- **Resource management**: lifecycle propio.

```c
// C opaque handle
typedef struct OpaqueHandle* Handle;
Handle create();
void destroy(Handle);
```

## 4. Entradas
- `lenguajes`: source y target.
- `boundary`: FFI boundary.
- `ownership_model`: who owns.

## 5. Salidas
- `binding_design`: cómo linkar.
- `implementation`: código.
- `error_handling`: cómo manejar errores.

## 6. Casos de Uso

### 6.1 Rust llamado desde Python
```rust
#[no_mangle]
extern "C" fn compute(data: *const u8, len: usize) -> u64 {
    // compute checksum
}
```

```python
import ctypes
lib = ctypes.CDLL('./lib.so')
lib.compute.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
lib.compute.restype = ctypes.c_uint64
```

### 6.2 C library wrapped in Rust
```rust
#[link(name = "crypto")]
extern "C" {
    fn encrypt(data: *mut u8, len: size_t) -> c_int;
}
```

### 6.3 Node.js con N-API
```cpp
napi_value Add(napi_env env, napi_callback_info info) {
    napi_value a, b;
    napi_get_cb_info(env, info, 2, &a, nullptr, nullptr, nullptr);
    // add...
}
```

## 7. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Double free | Ownership unclear | RAII, clear contract |
| ABI mismatch | Calling convention | Match conventions |
| GC retention | References from GC'd lang | Explicit lifetime |

## 8. Criterios de Aceptación
- [ ] FFI boundary bien definido.
- [ ] Ownership claro.
- [ ] Error handling correcto.