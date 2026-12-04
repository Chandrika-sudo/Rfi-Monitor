import ast
import os
from pathlib import Path
import shutil
import subprocess
import tokenize


def check_python(path, lines):
    issues = []
    with path.open("rb") as source:
        for token in tokenize.tokenize(source.readline):
            if token.type == tokenize.COMMENT:
                issues.append(f"{path}:{token.start[0]} source comment")
    if path.name == "__init__.py":
        return issues
    tree = ast.parse("\n".join(lines))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                name = alias.asname or alias.name.split(".")[0]
                if name not in names:
                    issues.append(f"{path}:{node.lineno} unused import {name}")
    return issues


def check_sources():
    backend = Path(__file__).resolve().parent
    root = backend.parent if (backend.parent / "docker-compose.yml").exists() else backend
    issues, checked = [], 0
    ignored = {"node_modules", "dist", "test-results", "playwright-report", "__pycache__"}
    for directory, folders, files in os.walk(root):
        folders[:] = [name for name in folders if not name.startswith(".") and name not in ignored]
        for name in files:
            path = Path(directory) / name
            if path.suffix not in {".py", ".sh", ".sql", ".yml"} and not name.startswith("Dockerfile"):
                continue
            if name in {"openapi.yml", "schema.yml"}:
                continue
            lines = path.read_text(encoding="utf-8-sig").splitlines()
            generated = "migrations" in path.parts and name == "0001_initial.py"
            if len(lines) >= 100 and not generated:
                issues.append(f"{path}: {len(lines)} lines")
            if path.suffix == ".py":
                issues.extend(check_python(path, lines))
            elif any(line.lstrip().startswith("#") for line in lines):
                issues.append(f"{path}: source comment")
            checked += 1
    if issues:
        raise SystemExit("\n".join(issues))
    print(f"Checked {checked} source files: no line-limit, comment or unused-import violations.")
    frontend = root / "frontend"
    node = shutil.which("node")
    if (frontend / "scripts/check_source.js").exists():
        if node and (frontend / "node_modules").exists():
            subprocess.run([node, str(frontend / "scripts/check_source.js")], check=True)
        else:
            print("Run npm run check in frontend for JavaScript, JSX, CSS and configuration verification.")


if __name__ == "__main__":
    check_sources()
