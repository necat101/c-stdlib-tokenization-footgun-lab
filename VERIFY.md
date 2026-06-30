# VERIFY – fresh clone (zig cc validated)

```
$ python3 -m py_compile generate_cases.py run_lab.py
py_compile: OK

$ python3 generate_cases.py
Wrote 55 cases to cases.json

$ python3 run_lab.py
Compiler: zig cc @ /tmp/zig-linux-x86_64-0.13.0/zig
Compile ok: True
Done. pass=111 fail=0 expected_fail=3 compile_ok=True
```

## Environment

- Python 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- Compiler: **zig cc 0.13.0** (`/tmp/zig-linux-x86_64-0.13.0/zig`)
- Compile command: `zig cc -std=c11 -Wall -Wextra -O2 c_tokenization_footgun_harness.c -o c_harness`
- Compile elapsed: ~0.4s
- Binary: c_harness, 21736 bytes
- Cases: 55
- Methods: 15
- Results: results_rows.csv (114 rows, 111 pass, 0 fail, 3 expected naive failures)
- strtok_r available: True
- strsep available: True

The C harness (`c_tokenization_footgun_harness.c`, 7849 bytes) compiles cleanly with `-std=c11 -Wall -Wextra` and runs all applicable cases. No UB. strtok input is always mutable copy, never a string literal. Banned/UB/unavailable cases correctly marked not_tested/not_run.

This is a compiler-validated fresh-clone verification.
