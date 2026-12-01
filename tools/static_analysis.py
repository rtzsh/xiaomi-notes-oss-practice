# -*- coding: utf-8 -*-
"""Lightweight static analysis used by the quality report.

It approximates the metrics SonarQube would report (method length, cyclomatic
complexity, TODO markers, printStackTrace, duplicated string literals) without
requiring a running SonarQube server.
"""
import os
import re
import json
import collections

ROOT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes"
SRC = os.path.join(ROOT, "src", "main", "java")

METHOD_RE = re.compile(
    r"^\s*(?:public|private|protected|static|final|synchronized|native|abstract|\s)*"
    r"[\w<>\[\], ?]+\s+(\w+)\s*\([^;]*\)\s*(?:throws [\w, .]+)?\s*\{")
CONTROL_RE = re.compile(r"\b(if|for|while|case|catch)\b|&&|\|\||\?")


def analyze_file(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    rel = os.path.relpath(path, SRC).replace("\\", "/")
    lines = text.splitlines()
    methods = []
    i = 0
    while i < len(lines):
        m = METHOD_RE.match(lines[i])
        if m and "new " not in lines[i]:
            start = i
            depth = lines[i].count("{") - lines[i].count("}")
            j = i
            while j + 1 < len(lines) and depth > 0:
                j += 1
                depth += lines[j].count("{") - lines[j].count("}")
            body = "\n".join(lines[start:j + 1])
            length = j - start + 1
            complexity = 1 + len(CONTROL_RE.findall(body))
            methods.append({"name": m.group(1), "line": start + 1,
                            "length": length, "complexity": complexity,
                            "file": rel})
            i = j
        i += 1
    return {
        "file": rel,
        "lines": len(lines),
        "methods": methods,
        "todo": len(re.findall(r"TODO|FIXME|XXX", text)),
        "print_stack": len(re.findall(r"printStackTrace\(", text)),
        "catch_exception": len(re.findall(r"catch\s*\(\s*Exception", text)),
        "hardcoded": len(re.findall(r'"[^"\n]{6,}"', text)),
        "syso": len(re.findall(r"System\.(out|err)\.", text)),
    }


files = []
for dirpath, _, names in os.walk(SRC):
    for name in names:
        if name.endswith(".java"):
            files.append(analyze_file(os.path.join(dirpath, name)))

methods = [m for f in files for m in f["methods"]]
lengths = sorted(m["length"] for m in methods)
complexities = sorted(m["complexity"] for m in methods)
long_methods = [m for m in methods if m["length"] > 50]
complex_methods = [m for m in methods if m["complexity"] > 10]

result = {
    "files": len(files),
    "lines": sum(f["lines"] for f in files),
    "methods": len(methods),
    "avg_method_length": round(sum(lengths) / len(lengths), 1),
    "max_method_length": lengths[-1],
    "median_method_length": lengths[len(lengths) // 2],
    "methods_over_50": len(long_methods),
    "avg_complexity": round(sum(complexities) / len(complexities), 2),
    "max_complexity": complexities[-1],
    "methods_over_10": len(complex_methods),
    "todo": sum(f["todo"] for f in files),
    "print_stack": sum(f["print_stack"] for f in files),
    "catch_exception": sum(f["catch_exception"] for f in files),
    "hardcoded": sum(f["hardcoded"] for f in files),
    "syso": sum(f["syso"] for f in files),
    "longest": sorted(methods, key=lambda x: -x["length"])[:8],
    "most_complex": sorted(methods, key=lambda x: -x["complexity"])[:8],
    "files_detail": [{k: v for k, v in f.items() if k != "methods"} for f in files],
}
os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
with open(os.path.join(ROOT, "build", "static-analysis.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(json.dumps({k: v for k, v in result.items()
                  if k not in ("longest", "most_complex", "files_detail")},
                 ensure_ascii=False, indent=2))
print("longest:", [(m["file"], m["name"], m["length"]) for m in result["longest"]])
print("complex:", [(m["file"], m["name"], m["complexity"]) for m in result["most_complex"]])
