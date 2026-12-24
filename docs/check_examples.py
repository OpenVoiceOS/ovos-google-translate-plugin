"""Compare the tables and examples of README.md and docs/ with the source.

Reads the files as text. Imports the standard library only.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = "ovos_google_translate_plugin"
INHERITED = {"translate_list", "translate_dict"}  # from LanguageTranslator
errors = []
counts = {}


def check(name, ok, detail):
    counts[name] = counts.get(name, 0) + 1
    if not ok:
        errors.append(f"{name}: {detail}")


def rows(text, header):
    """Cells of each body row of the table that starts with `header`."""
    lines = iter(text.splitlines())
    for line in lines:
        if line.startswith(header):
            next(lines)
            out = []
            for row in lines:
                if not row.startswith("|"):
                    break
                out.append([c.strip().replace("`", "") for c in row.strip("|").split("|")])
            return out
    return []


source = (ROOT / MODULE / "__init__.py").read_text()
tree = ast.parse(source)
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
pages = {p: p.read_text() for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
readme = pages[ROOT / "README.md"]
config = pages[ROOT / "docs" / "configuration.md"]
python = pages[ROOT / "docs" / "python.md"]
index = pages[ROOT / "docs" / "index.md"]

classes = {n.name: {f.name: f for f in n.body if isinstance(f, ast.FunctionDef)}
           for n in tree.body if isinstance(n, ast.ClassDef)}

# entry points
keys = {"opm.lang.translate": "language.translation_module",
        "opm.lang.detect": "language.detection_module"}
expected = sorted([name, group, target.split(":")[1], keys[group]]
                  for group, eps in project["entry-points"].items() for name, target in eps.items())
documented = sorted(rows(config, "| Entry point name |"))
check("entry points", documented == expected, f"page {documented} != pyproject {expected}")

# the README config block selects the entry points, and its key table names the same keys
block = json.loads(re.search(r"```json\n(.*?)```", readme, re.S).group(1))["language"]
selected = {f"language.{k}": v for k, v in block.items()}
check("config block", selected == {row[3]: row[0] for row in expected}, f"README block {selected}")
documented = sorted(r[0] for r in rows(readme, "| Key |"))
check("config keys", documented == sorted(keys.values()), f"README keys {documented}")

# the fallback block of configuration.md is keyed by the translator entry point
block = json.loads(re.findall(r"```json\n(.*?)```", config, re.S)[-1])["language"]
translator = list(project["entry-points"]["opm.lang.translate"])
check("fallback block", block == {name: {} for name in translator}, f"configuration.md block {block}")

# request
tx =next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "google_tx")
assigns = {n.targets[0].id: n.value for n in ast.walk(tx) if isinstance(n, ast.Assign)}
url = ast.literal_eval(assigns["url"])
check("url", f"`{url}`" in config, f"configuration.md does not name {url}")
params = {k.value: v for k, v in zip(assigns["params"].keys, assigns["params"].values)}
table = dict(rows(config, "| Parameter |"))
check("parameters", sorted(table) == sorted(params), f"page {sorted(table)} != code {sorted(params)}")
for key, value in params.items():
    if isinstance(value, ast.Constant):
        check("parameters", table.get(key) == value.value, f"{key}: {table.get(key)} != {value.value}")

# methods
expected = {}
for cls, funcs in classes.items():
    for name, func in funcs.items():
        if name.startswith("_") or name == "available_languages":
            continue
        args = [a.arg for a in func.args.args[1:]]
        first = len(args) - len(func.args.defaults)
        for i, default in enumerate(func.args.defaults):
            args[first + i] += "=" + json.dumps(ast.literal_eval(default))
        expected[f"{cls}.{name}"] = f"{cls}.{name}({', '.join(args)})"
documented = sorted(r[0] for r in rows(python, "| Method |"))
check("methods", documented == sorted(expected.values()),
      f"page {documented} != code {sorted(expected.values())}")

# python examples: they parse, and they use names that the source has
for path, text in pages.items():
    for code in re.findall(r"```python\n(.*?)```", text, re.S):
        objects = {}
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom) and node.module == MODULE:
                for alias in node.names:
                    check("examples", alias.name in classes, f"{path.name}: no class {alias.name}")
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) \
                    and isinstance(node.value.func, ast.Name) and node.value.func.id in classes:
                objects[node.targets[0].id] = node.value.func.id
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and isinstance(node.func.value, ast.Name) and node.func.value.id in objects:
                method = node.func.attr
                cls = objects[node.func.value.id]
                check("examples", method in classes[cls] or method in INHERITED,
                      f"{path.name}: {cls} has no method {method}")

# index lists each page
listed = sorted(re.findall(r"^\| \[[^]]+\]\(([a-z-]+\.md)\)", index, re.M))
present = sorted(p.name for p in pages if p.parent.name == "docs" and p.name != "index.md")
check("index", listed == present, f"index {listed} != docs/ {present}")

print("compared: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
for error in errors:
    print(f"FAIL {error}")
sys.exit(1 if errors else 0)
