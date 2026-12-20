# Rust DLL Proxy Template

![Screenshot](screenshot.png)
_File explorer showing both `winmm.dll` (proxy) and `winmm_real.dll` (a real system DLL that is copied from elsewhere) in FL Studio's directory_

A template for creating a DLL proxy in Rust. This lets you run your own code inside any Windows process that loads a specific DLL, by replacing that DLL with a proxy that forwards all calls to the original.

## What is a DLL Proxy?

When a Windows program loads a DLL (like `winmm.dll`), it looks in its own directory first. If you place a proxy DLL with the same name there, the program loads your DLL instead. Your DLL then forwards all function calls to the real system DLL, so the program works normally - but your code also runs inside the process.

## How This Template Works

1. `winmm.dll`: The proxy DLL (your code). Built from Rust.
2. `winmm.def`: A .def file that tells the linker to forward all 180 exports to `winmm_real.dll`.
3. `winmm_real.dll`: A copy of the real system `winmm.dll`. The proxy forwards calls to this.
4. `./src/lib.rs`: Minimal Rust code. Just `DllMain` returning success. Add your code here.
5. `build.rs`: 3 lines. Tells the linker to use the .def file.

When FL Studio (or any program that imports winmm.dll) starts, it loads our proxy. The proxy forwards all winmm calls to `winmm_real.dll` (the real system DLL), so the program works normally. But `DllMain` runs our code first, giving us a foothold inside the process.

## Setup

### Prerequisites

- Rust (with `cargo`) installed on Windows
- A linker (such as `rust-lld`) that supports `.def` files
- The target program must import the DLL you're proxying (`winmm.dll` in this case)

### Build

```
cd Rust-DLL-Proxy-Template
cargo build --release
```

The output DLL will be at `target/release/winmm.dll`.

### Deploy

1. Copy `./target/release/winmm.dll` to the target program's directory
2. Copy `C:\Windows\System32\winmm.dll` to the same directory as `winmm_real.dll`
3. Launch the target program

### Verify

The proxy loads transparently. The target program should work normally. You can add debug output (like writing a file in DllMain) to confirm your code ran.

## Customising

### Proxy a Different DLL

1. Change the `[lib] name` in `Cargo.toml` to match the target DLL name
2. Extract exports and generate a .def file using the included script:
   ```
   python get_exports.py C:\Windows\System32\target.dll target.def
   ```
   This creates a .def file that forwards all exports to `target_real.dll`
3. Copy `C:\Windows\System32\target.dll` to the target program's directory as `target_real.dll`
4. Update `src/lib.rs` if needed

### Add Your Code

Put your code in `DllMain` in `src/lib.rs`. This runs when the DLL is loaded, before the target program's main function.

```rust
#[unsafe(export_name = "DllMain")]
pub extern "system" fn DllMain(hinst: *mut c_void, reason: u32, _reserved: *mut c_void) -> i32 {
    const DLL_PROCESS_ATTACH: u32 = 1;
    if reason != DLL_PROCESS_ATTACH {
        return 1;
    }
    // Your code here
    1
}
```

### Generate .def File for Any DLL

First, extract the export list from the target DLL using the included script:

Then generate the .def file from the export list:

Use this Python script to generate a .def file from any DLL:

```python
import pefile
pe = pefile.PE(r"C:\Windows\System32\target.dll")
syms = [e.name.decode() for e in pe.DIRECTORY_ENTRY_EXPORT.symbols if e.name]
with open("target.def", "w") as f:
    f.write("EXPORTS\n")
    for s in syms:
        f.write(f"    {s} = target_real.{s}\n")
```

Then copy the real DLL as `target_real.dll`.

## Important: Avoiding Circular References

The forwarding target name in the .def file **must be different** from the proxy
DLL name. If the proxy is `winmm.dll` and the .def forwards to `winmm`, the
proxy imports from itself, creating a circular reference that crashes on load.

Always use a distinct name for the real DLL copy:
- Proxy: `winmm.dll`
- Real copy: `winmm_real.dll`
- .def entry: `func = winmm_real.func`

The `get_exports.py` script handles this via the `--prefix` option:
```
python get_exports.py target.dll target.def --prefix target_real
```

## How It Works (Technical)

1. The target program imports `winmm.dll` (or whatever DLL you're proxying)
2. Windows searches the application directory first, finds our proxy
3. The proxy's `DllMain` runs our code
4. All function calls from the target program go through our proxy
5. The .def file forwards each call to `winmm_real.dll` (the real system DLL)
6. The target program works normally, but our code ran inside its process

## Files

| File                | Purpose                                  |
| ------------------- | ---------------------------------------- |
| `src/lib.rs`        | Minimal Rust code (`DllMain`)            |
| `Cargo.toml`        | Rust project config                      |
| `build.rs`          | Passes .def file to linker (3 lines)     |
| `winmm.def`         | Forwards 180 exports to `winmm_real.dll` |
| `winmm_exports.txt` | Source list of all winmm exports         |

## License

This project is licensed under the GNU General Public License v3.0 or later (GPL-3.0-or-later).
See [https://www.gnu.org/licenses/gpl-3.0.html](https://www.gnu.org/licenses/gpl-3.0.html) for details.
