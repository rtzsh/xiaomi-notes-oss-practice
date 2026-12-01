# -*- coding: utf-8 -*-
"""Collect source metrics for the reports."""
import subprocess, os, re, json

ROOT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes"
SRC = os.path.join(ROOT, "src", "main", "java")


def strip_block_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def count_file(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    total = len(lines)
    comment = 0
    code = 0
    in_block = False
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if in_block:
            comment += 1
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("//"):
            comment += 1
            continue
        if s.startswith("/*"):
            comment += 1
            if "*/" not in s:
                in_block = True
            continue
        code += 1
    return total, code, comment


files = []
for dirpath, _, names in os.walk(SRC):
    for name in names:
        if name.endswith(".java"):
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, SRC).replace("\\", "/")
            total, code, comment = count_file(p)
            files.append({"file": rel, "total": total, "code": code, "comment": comment})

files.sort(key=lambda x: x["file"])
tot = sum(f["total"] for f in files)
code = sum(f["code"] for f in files)
comment = sum(f["comment"] for f in files)

pkgs = {}
for f in files:
    pkg = os.path.dirname(f["file"]).replace("/", ".")
    pkgs.setdefault(pkg, {"files": 0, "total": 0, "code": 0, "comment": 0})
    pkgs[pkg]["files"] += 1
    pkgs[pkg]["total"] += f["total"]
    pkgs[pkg]["code"] += f["code"]
    pkgs[pkg]["comment"] += f["comment"]

# git diff stat
numstat = subprocess.check_output(["git", "diff", "--numstat", "master..develop"], cwd=ROOT, text=True)
added = deleted = 0
per_file = {}
for line in numstat.splitlines():
    a, d, path = line.split("\t")
    if path.endswith(".java"):
        added += int(a)
        deleted += int(d)
        per_file[path] = (int(a), int(d))

# count added comment lines in the diff
diff = subprocess.check_output(["git", "diff", "master..develop", "--", "*.java"], cwd=ROOT, text=True, errors="replace")
c_added = 0
for line in diff.splitlines():
    if line.startswith("+") and not line.startswith("+++"):
        s = line[1:].strip()
        if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
            c_added += 1

result = {
    "files": len(files), "total_lines": tot, "code_lines": code, "comment_lines": comment,
    "added_java_lines": added, "deleted_java_lines": deleted,
    "added_comment_lines": c_added, "packages": pkgs, "per_file": per_file,
}
with open(os.path.join(ROOT, "build", "metrics.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("files", len(files), "total", tot, "code", code, "comment", comment)
print("diff java +", added, "-", deleted, "comment added", c_added)
for p, v in pkgs.items():
    print(p, v)
