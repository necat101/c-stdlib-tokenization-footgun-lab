# HN Thread Access Evidence

- **HN item ID:** 18687774
- **Title:** String tokenization in C
- **URL:** https://news.ycombinator.com/item?id=18687774
- **Linked article:** https://onebyezero.blogspot.com/2018/12/string-tokenization-in-c.html
- **Tool used:** Hacker News Firebase API via `hackernews` CLI
- **Comments fetched:** 88
- **Fetch date:** 2026-06-30
- **Raw dump:** `hn_18687774.json`

The HN thread was read BEFORE writing README.md. Comment sentiments in the README summarize the actual thread discussion – no quotes were fabricated.

Key themes observed:
- strtok mutates input, hidden state, not thread-safe/reentrant
- strtok_r fixes state with explicit saveptr, still mutates, POSIX not ISO C, different API
- adjacent delimiters collapse empty fields – empty tokens lost
- delimiter sets vs real grammar – tokenization != parsing
- parsing correct inputs vs reporting useful errors on malformed inputs
- strspn/strcspn as explicit non-mutating alternatives
- strsep preserves empty fields, BSD/GNU, not ISO C, portability-limited
- NUL-terminated strings vs length-tracked / string_view / pointer+length spans
- config-file parsing vs real parsers – strtok breaks on escapes, streams, etc.
- regex / lex / yacc / re2c arguments
- strncat/strncpy "safe version" confusion
- atoi/atol vs strtol error handling
- string handling in C is painful – higher-level languages / parser generators / hand-written state machines advocated
- strtok defended as simple/well-defined for narrow delimiter splitting
- empty tokens: losing them good for user input, wrong for CSV/config
- NUL-termination vs length-tracked (Rust str, D slices, C++ string_view)
- strtok on const strings bus faults
- no backup/undo with strtok
- example code safety debate
- parser generators: lex/flex, yacc/bison, re2c, ragel
- Unicode / wcstok_s / strtok_s
- ISO C vs POSIX/BSD/GNU vs compiler diagnostics vs sanitizers vs parser correctness vs production security are separate questions

All of the above informed the case selection and README sentiment summary.
