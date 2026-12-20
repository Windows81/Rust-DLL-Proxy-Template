#!/usr/bin/env python3
"""Extract export symbol names from a DLL.

Usage:
    python get_exports.py <path_to_dll> [output_file]

Example:
    python get_exports.py C:\\Windows\\System32\\winmm.dll winmm_exports.txt
"""

import argparse
import pefile
import sys
import os


def get_exports(dll_path: str) -> list[str]:
    pe = pefile.PE(dll_path)
    if not hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
        print("No exports found in", dll_path)
        return []

    syms = [
        exp.name.decode("utf-8", "replace")
        for exp in pe.DIRECTORY_ENTRY_EXPORT.symbols
        if exp.name
    ]
    return syms


def generate_def(dll_name: str, syms: list[str]):
    return '\n'.join([
        'EXPORTS',
        *(f'    {s} = {dll_name}.{s}' for s in syms),
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('in_dll_path', type=str)
    parser.add_argument('out_def_path', type=str, default=None)
    parser.add_argument('--target', type=str, default=None)
    args = parser.parse_args()

    in_path = args.in_dll_path
    assert isinstance(in_path, str)

    if not os.path.isfile(in_path):
        print("Error: file not found:", in_path)
        sys.exit(1)

    syms = get_exports(in_path)
    print(f"Found {len(syms)} exports in {in_path}")

    out_path = args.out_def_path
    target = args.target
    if not target:
        target = os.path.splitext(os.path.basename(in_path))[0] + "_real"
    assert isinstance(target, str)

    if out_path is not None:
        assert isinstance(out_path, str)
        with open(out_path, "w") as f:
            f.write(generate_def(target, syms))
        print(f"Written to {out_path}")
    else:
        for s in syms:
            print(s)


if __name__ == "__main__":
    main()
