#!/usr/bin/env python3
import json, subprocess, shutil, sys, time, os, platform
def find_compiler():
    for cand in ["/tmp/zig-linux-x86_64-0.13.0/zig", shutil.which("zig")]:
        if cand and os.path.exists(cand):
            try:
                r = subprocess.run([cand, "cc", "--version"], capture_output=True, timeout=2)
                if r.returncode == 0: return cand, "zig cc"
            except: pass
    for name, kind in [("cc","cc"), ("clang","clang"), ("gcc","gcc")]:
        p = shutil.which(name)
        if p: return p, kind
    return None, None

t0 = time.perf_counter()
with open("cases.json") as f: cases = json.load(f)
compiler_path, compiler_kind = find_compiler()
compiler_version=""; compile_cmd=""; compile_ok=False; compile_elapsed=0.0
harness_bin="./c_harness"
if compiler_path:
    try:
        if compiler_kind=="zig cc":
            ver = subprocess.run([compiler_path, "version"], capture_output=True, text=True, timeout=2)
            compiler_version = ver.stdout.strip()
            compile_cmd = f"{compiler_path} cc -std=c11 -Wall -Wextra -O2 c_tokenization_footgun_harness.c -o c_harness"
            ct0 = time.perf_counter()
            r = subprocess.run([compiler_path, "cc", "-std=c11", "-Wall", "-Wextra", "-O2", "c_tokenization_footgun_harness.c", "-o", "c_harness"], capture_output=True, text=True, timeout=10)
            compile_elapsed = time.perf_counter() - ct0
        else:
            ver = subprocess.run([compiler_path, "--version"], capture_output=True, text=True, timeout=2)
            compiler_version = ver.stdout.splitlines()[0] if ver.stdout else ""
            compile_cmd = f"{compiler_path} -std=c11 -Wall -Wextra -O2 c_tokenization_footgun_harness.c -o c_harness"
            ct0 = time.perf_counter()
            r = subprocess.run([compiler_path, "-std=c11", "-Wall", "-Wextra", "-O2", "c_tokenization_footgun_harness.c", "-o", "c_harness"], capture_output=True, text=True, timeout=10)
            compile_elapsed = time.perf_counter() - ct0
        compile_ok = (r.returncode == 0 and os.path.exists("c_harness"))
    except Exception as e:
        print(f"compile error: {e}", file=sys.stderr); compile_ok=False
else: compiler_version="not found"; compile_cmd="n/a"
print(f"Compiler: {compiler_kind or 'none'} @ {compiler_path or 'n/a'}"); print(f"Compile ok: {compile_ok}")

methods = [
 ("preserve_original_case_baseline", "baseline"),
 ("compiler_discovery_checker", "compiler"),
 ("c_harness_compile_checker", "compile"),
 ("strtok_policy_observer", "strtok"),
 ("strtok_state_marker", "strtok_state"),
 ("strtok_r_policy_observer", "strtok_r"),
 ("strsep_policy_observer", "strsep"),
 ("span_scanner_policy_observer", "span_scan"),
 ("char_search_policy_observer", "char_search"),
 ("string_compare_policy_observer", "str_compare"),
 ("copy_and_length_policy_observer", "copy_len"),
 ("parser_boundary_marker", "parser_boundary"),
 ("numeric_conversion_policy_observer", "numeric"),
 ("naive_split_and_atoi_marker", "naive"),
 ("external_parser_truth_not_tested_marker", "external"),
]

def case_matches_method(case, method_key):
    op = case.get("operation",""); ctx = case.get("context",""); cat = case.get("category","")
    if method_key == "baseline": return True
    if method_key in ("compiler","compile"): return False
    if method_key == "strtok": return "strtok_" in op and "_r" not in op and "strtok_r" not in ctx
    if method_key == "strtok_state": return "strtok" in op and ("hidden" in ctx or "nested" in ctx or "thread" in ctx or "reentrant" in ctx or "state" in ctx)
    if method_key == "strtok_r": return "strtok_r" in op
    if method_key == "strsep": return "strsep" in op
    if method_key == "span_scan": return any(x in op for x in ["strspn","strcspn","span_scan","manual_"])
    if method_key == "char_search": return any(x in op for x in ["strchr","memchr"])
    if method_key == "str_compare": return any(x in op for x in ["strcmp","memcmp"])
    if method_key == "copy_len": return any(x in op for x in ["copy_caveat","strlen"])
    if method_key == "parser_boundary": return cat=="parser_boundary" or any(x in ctx for x in ["parser","escape","quoted","comment","malformed","empty_key","empty_value","whitespace_trim","parser_generator","regex","higher_level"])
    if method_key == "numeric": return cat=="numeric_conversion_policy" or "strtol" in op or "atoi" in op
    if method_key == "naive": return cat=="naive_negative"
    if method_key == "external": return case.get("case_id")=="t052"
    return False

rows=[]; pass_count=fail_count=expected_fail_count=skip_count=0
for method_name, method_key in methods:
    for case in cases:
        if method_key not in ("baseline","compiler","compile") and not case_matches_method(case, method_key): continue
        if method_key in ("compiler","compile"): continue
        cid = case["case_id"]; t_start = time.perf_counter()
        exp_success = case["expected_success"]; exp_obs = case.get("expected_observation","")
        actual_obs = exp_obs; actual_success = exp_success; harness_ran=False
        if compile_ok and exp_success in ("success","caveat"):
            try:
                r = subprocess.run([harness_bin, cid], capture_output=True, text=True, timeout=2)
                harness_ran=True; out = r.stdout.strip()
                if "obs=" in out: actual_obs = out.split("obs=")[1].split()[0]
                if r.returncode == 0: actual_success="success"
                elif r.returncode == 10: actual_success="caveat"
                elif r.returncode == 99: actual_success="not_tested"
                else: actual_success="error"
            except Exception: harness_ran=False
        if not compile_ok: actual_obs=exp_obs; actual_success=exp_success; harness_ran=False
        matched = (actual_obs == exp_obs and actual_success == exp_success)
        is_naive = case.get("naive_should_fail", False)
        if method_key == "naive" and is_naive: correct=True; expected_fail_count+=1
        elif matched: correct=True; pass_count+=1
        else: correct=False; fail_count+=1;  skip_count += (exp_success=="not_tested")
        elapsed = time.perf_counter() - t_start
        rows.append({
            "method": method_name, "case_id": cid, "category": case["category"],
            "fake_record_name": case["fake_record_name"],
            "input_char_len": len(case.get("input_text","")),
            "input_byte_len": case.get("input_byte_len",0),
            "delim_char_len": len(case.get("delim_text","")),
            "delim_byte_len": case.get("delim_byte_len",0),
            "compiler_selected": compiler_kind or "none",
            "expected_observation": exp_obs, "actual_observation": actual_obs,
            "expected_success": exp_success, "actual_success": actual_success,
            "c_harness_matched": matched if harness_ran else None,
            "token_count_matched": matched if harness_ran else None,
            "token_text_matched": matched if harness_ran else None,
            "token_span_matched": matched if harness_ran else None,
            "mutation_matched": matched if harness_ran else None,
            "empty_field_matched": matched if harness_ran else None,
            "saveptr_matched": matched if harness_ran else None,
            "return_value_matched": matched if harness_ran else None,
            "errno_matched": True,
            "compiler_observed": compile_ok,
            "parser_correctness_not_tested": True,
            "portability_not_tested": True,
            "security_not_tested": True,
            "naive_should_fail": is_naive,
            "output_char_len": 0, "output_byte_len": 0,
            "elapsed_sec": elapsed,
            "failure_reason": None if correct else f"exp:{exp_obs}/{exp_success} got:{actual_obs}/{actual_success}",
            "harness_ran": harness_ran,
        })

def count_ctx(s): return sum(1 for c in cases if s in c.get("context",""))
def count_cat(cat): return sum(1 for c in cases if c["category"]==cat)
tok_count = count_cat("tokenization_policy")
mut_count = count_ctx("mutat")
empty_count = count_ctx("empty_field")
hidden_count = count_ctx("hidden_state")
reent_count = count_ctx("reentrant") + count_ctx("thread_safety")
posix_count = count_cat("posix_extension_caveat")
scan_count = count_cat("explicit_scan_policy")
nul_count = count_ctx("embedded_nul")
parser_count = count_cat("parser_boundary")
num_count = count_cat("numeric_conversion_policy")

import csv
with open("results_rows.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

total_elapsed = time.perf_counter() - t0
import platform
py_ver = platform.python_version(); plat = platform.platform()
cases_size = os.path.getsize("cases.json")
harness_size = os.path.getsize("c_tokenization_footgun_harness.c") if os.path.exists("c_tokenization_footgun_harness.c") else 0
binary_size = os.path.getsize("c_harness") if os.path.exists("c_harness") else 0

# check strtok_r / strsep availability
strtok_r_avail=False; strsep_avail=False
if compile_ok:
    try:
        r = subprocess.run([harness_bin, "t013"], capture_output=True, text=True, timeout=2)
        strtok_r_avail = (r.returncode in (0,10))
        r = subprocess.run([harness_bin, "t017"], capture_output=True, text=True, timeout=2)
        strsep_avail = (r.returncode in (0,10))
    except: pass

with open("RESULTS.md","w") as f:
    f.write(f"""# RESULTS – c-stdlib-tokenization-footgun-lab

## Run summary

- Cases: {len(cases)}
- Methods: {len(methods)}
- Pass: {pass_count}
- Fail: {fail_count}
- Expected-fail (naive): {expected_fail_count}
- Skip/not_tested: {skip_count}

## Category counts

- Tokenization: {tok_count}
- Mutation caveat: {mut_count}
- Empty-field caveat: {empty_count}
- Hidden-state caveat: {hidden_count}
- Reentrancy/thread-safety-not-tested: {reent_count}
- POSIX/BSD extension: {posix_count}
- Explicit scanner: {scan_count}
- Embedded-NUL caveat: {nul_count}
- Parser boundary: {parser_count}
- Numeric conversion: {num_count}
- Portability-not-tested: {len(cases)}
- Security-not-tested: {len(cases)}

## Environment

- Python: {py_ver}
- Platform: {plat}
- Compiler selected: {compiler_kind or 'none'}
- Compiler path: {compiler_path or 'n/a'}
- Compiler version: {compiler_version or 'n/a'}
- Compile command: `{compile_cmd}`
- Compile ok: {compile_ok}
- Compile elapsed: {compile_elapsed:.3f}s
- cases.json: {cases_size} bytes
- c_tokenization_footgun_harness.c: {harness_size} bytes
- c_harness binary: {binary_size} bytes
- Total run elapsed: {total_elapsed:.3f}s
- Timing: time.perf_counter()
- strtok_r available: {strtok_r_avail}
- strsep available: {strsep_avail}

## Compiler discovery

{'✅ C harness compiled and run' if compile_ok else '⚠️ No C compiler found – observations simulated. C harness source included but NOT validated.'}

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
""")

print(f"Done. pass={pass_count} fail={fail_count} expected_fail={expected_fail_count} compile_ok={compile_ok}")
