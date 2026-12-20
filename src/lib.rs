// src/lib.rs - FLMCP proxy DLL (single-file proxy, no companion DLL needed)
// Forwards all winmm exports via winmm.def to winmm_real.dll.
// Minimal Rust code - all forwarding is handled by the .def file.

#![allow(non_snake_case)]

use std::ffi::c_void;

#[unsafe(export_name = "DllMain")]
pub extern "system" fn DllMain(_hinst: *mut c_void, _reason: u32, _reserved: *mut c_void) -> i32 {
    1
}
