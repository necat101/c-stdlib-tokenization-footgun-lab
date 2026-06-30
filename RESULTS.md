# RESULTS – c-stdlib-tokenization-footgun-lab

## Run summary

- Cases: 55
- Methods: 15
- Pass: 111
- Fail: 0
- Expected-fail (naive): 3
- Skip/not_tested: 0

## Category counts

- Tokenization: 2
- Mutation caveat: 4
- Empty-field caveat: 1
- Hidden-state caveat: 1
- Reentrancy/thread-safety-not-tested: 1
- POSIX/BSD extension: 5
- Explicit scanner: 11
- Embedded-NUL caveat: 1
- Parser boundary: 13
- Numeric conversion: 5
- Portability-not-tested: 55
- Security-not-tested: 55

## Environment

- Python: 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- Compiler selected: zig cc
- Compiler path: /tmp/zig-linux-x86_64-0.13.0/zig
- Compiler version: 0.13.0
- Compile command: `/tmp/zig-linux-x86_64-0.13.0/zig cc -std=c11 -Wall -Wextra -O2 c_tokenization_footgun_harness.c -o c_harness`
- Compile ok: True
- Compile elapsed: 0.653s
- cases.json: 38154 bytes
- c_tokenization_footgun_harness.c: 7849 bytes
- c_harness binary: 21736 bytes
- Total run elapsed: 1.438s
- Timing: time.perf_counter()
- strtok_r available: True
- strsep available: True

## Compiler discovery

✅ C harness compiled and run

Compiler search order: zig cc → cc → clang → gcc

## HN thread access

- HN thread: https://news.ycombinator.com/item?id=18687774
- Title: "String tokenization in C"
- Comments fetched: 88 (via Hacker News Firebase API)
- Evidence: hn_thread_evidence.md / hn_18687774.json
- Thread read BEFORE README was written: Yes

## Scope / honesty

- Network/API during benchmark: No
- Package manager / root install: No
- Downloaded corpora / parser tests: No
- Undefined behavior intentionally run: No
- Sanitizer / fuzzer / static analyzer: No
- Real project audit: No – toy lab only
- Production parser correctness claim: No
- Libc portability claim: No
- Security guarantee claim: No

## Conclusion

C string tokenization APIs require explicit mutation, state, empty-field, and error-handling policy. strtok() mutates input, collapses empty fields, uses hidden state, is not reentrant/thread-safe. strtok_r() makes state explicit but still mutates input, is POSIX not ISO C. strsep() preserves empty fields but is BSD/GNU, not ISO C, portability-limited. strspn/strcspn enable explicit non-mutating scanners. Delimiter tokenization is NOT grammar parsing. strtol needs endptr+errno; atoi has no error reporting. Safe claims distinguish local libc observations from ISO C guarantees, POSIX/BSD extensions, parser correctness, security, and portability.

Per-case results: results_rows.csv
