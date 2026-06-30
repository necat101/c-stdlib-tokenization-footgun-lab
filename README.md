# c-stdlib-tokenization-footgun-lab

A small, local correctness and safety lab about C standard library string tokenization, delimiter handling, mutable buffers, hidden state, reentrancy, empty-field semantics, explicit scanner loops, and numeric-conversion side footguns, inspired by a Hacker News thread on string tokenization in C.

**This is a toy lab, not a production parser, not a config-file parser, not a CSV parser, and not a proof of memory safety.**

## Hacker News thread

- **HN thread:** https://news.ycombinator.com/item?id=18687774
- **Title:** "String tokenization in C"
- **Link:** https://onebyezero.blogspot.com/2018/12/string-tokenization-in-c.html
- **Comments fetched:** 88, via the Hacker News Firebase API
- **Thread read before README was written:** Yes – see `hn_thread_evidence.md`

### What HN users were actually debating

HN commenters argued `strtok` is awkward because it mutates its input and uses hidden state. Others defended `strtok` as simple and well-defined for narrow delimiter splitting.

**`strtok` mutates its input** by writing NUL bytes into the buffer. It uses hidden internal/static state, is not thread-safe or reentrant, and has no way to back up/undo. Passing a `const` string will bus fault on systems with read-only .rodata.

**Repeated delimiters and empty fields matter.** `strtok` collapses adjacent delimiters – empty tokens are lost. This can be desirable for user input with extra whitespace, but is wrong for CSV/config-like fields where empty values are significant.

**Parsing correct inputs is different from reporting useful errors on malformed inputs.** Tokenization is not real parsing. Delimiter tokenization is not a grammar parser.

**`strspn`/`strcspn` came up as explicit alternatives.** These are ANSI C90, non-mutating, and can express simple scans explicitly.

**`strtok_r` fixes some state issues but changes the API and still mutates input.** It's POSIX, not ISO C.

**`strsep` can preserve empty fields but is not ISO C and has portability caveats.** BSD/GNU, widely available on Unix but not on Windows.

**NUL-terminated strings, missing string slices, pointer-plus-length spans, copying, and buffer ownership came up repeatedly.**

**C string handling was described as painful but also sometimes necessary for low-level work.**

**Some commenters argued for higher-level languages, parser generators, regex, lex/yacc/re2c, or hand-written state machines.**

**`atoi`/`atol` versus `strtol` error handling came up as another libc API-design footgun.**

**`strncat` / `strncpy` style "safe version" confusion also came up.**

Other recurring themes: example code safety, config-file parsing vs real parsers, comment-character stripping breaking user data, escape sequences, regex vs hand-written lexers, state machines / DFAs, Unicode / `wcstok_s` / `strtok_s`, UTF-8 strings with ASCII delimiters, parser generators, and "just use a properly suited language for string manipulation."

The thread distinguished carefully between: ISO C behavior, POSIX/BSD/GNU extensions, local libc behavior, compiler diagnostics, sanitizer findings, parser correctness, and production security. These are separate questions.

### Hacker News thread access

The HN thread at https://news.ycombinator.com/item?id=18687774 was accessed via the Hacker News Firebase API (`hackernews` CLI) **before** writing this README. Comment sentiments above are summarized from 88 fetched comments. No direct quotes are fabricated; paraphrasing is used throughout. See `hn_thread_evidence.md` and `hn_18687774.json` for auditability.

## What this lab does

Tests C tokenization footguns in a tiny reproducible way, using a generated C harness compiled by zig cc (if available) driven by Python.

- `strtok` – mutates input buffer, collapses empty fields, hidden state, not thread-safe
- `strtok_r` – explicit saveptr, still mutates, POSIX not ISO C
- `strsep` – preserves empty fields, BSD/GNU not ISO C
- `strspn` / `strcspn` – explicit non-mutating scanner
- `strchr` / `memchr` – delimiter search
- `strcmp` / `memcmp` – token comparison
- Token copying – bounded buffer caveats
- `strtol` – end pointer + errno policy, vs `atoi` no-error caveat
- Parser boundary markers – quoted fields, escapes, comments, malformed input – out of scope

**No UB is intentionally run.** No string literals passed to `strtok`/`strsep`. No buffer overflows. No thread races.

All inputs are deterministic synthetic fake strings. No real corpora, no user data, no network access.

## Scope limits

- NOT a production parser / config-file parser / CSV parser
- NOT a Unicode tokenizer
- NOT a sanitizer / fuzzer / static analyzer
- NOT a libc conformance suite
- NOT a proof of memory safety
- No external C libraries, no PCRE, no regex, no lex/yacc
- No apt / sudo / Docker / package managers
- No network calls during the benchmark

Safe claims distinguish: local compiler/libc observations vs ISO C guarantees vs POSIX/BSD/GNU extensions vs parser correctness vs security vs portability.

## Running the lab

```bash
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
python3 run_lab.py
```

`run_lab.py` searches for a compiler in order: `zig cc`, `cc`, `clang`, `gcc`.

## Results

See [RESULTS.md](RESULTS.md) and [results_rows.csv](results_rows.csv).

Compiler-validated with **zig cc 0.13.0**.

## Files

- `generate_cases.py` – generate 55 deterministic synthetic test cases
- `run_lab.py` – find compiler, compile C harness, run cases, write RESULTS.md
- `c_tokenization_footgun_harness.c` – C tokenization footgun observer (no UB)
- `cases.json` – generated test cases
- `results_rows.csv` – per-case / per-method results
- `RESULTS.md` – summary with honest scope notes
- `hn_thread_evidence.md` – HN thread access evidence
- `hn_18687774.json` – raw HN comments (88)

## License

MIT
