#!/usr/bin/env python3
"""Confere os guias e monta a pasta _site/ que é publicada no GitHub Pages.

Verificações (qualquer erro interrompe a publicação):
  - todo arquivo listado em docs/toc.json existe;
  - links entre artigos ("./outro.md") apontam para artigos que existem;
  - links para a referência ("../reference/SafeWay.json/paths/...") apontam
    para uma operação que existe na spec e não está marcada como x-internal;
  - imagens locais ("../assets/...") existem.

A pasta _site/ recebe só o que o site usa. Ficam de fora: postman/, tools/,
README.md e artigos com "internal: true" no frontmatter.

As specs .json são publicadas sem as operações com "x-internal: true", sem
as tags que ficarem vazias e sem os schemas usados só por essas operações.
Assim o que é interno também não aparece no arquivo da spec baixado do site.

Uso:  python3 tools/build_site.py          (verifica e monta _site/)
      python3 tools/build_site.py --check  (só verifica)
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "_site"

# Mesmo mapeamento de SPEC_PAGES em assets/js/guides.js:
# nome do arquivo citado nos links dos artigos -> spec servida pelo site.
SPEC_FILES = {"SafeWay.json": "specs/safeway.json"}

PUBLISH = ["index.html", "reference.html", ".nojekyll", "assets"]

LINK = re.compile(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"")
FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
METHODS = {"get", "put", "post", "delete", "patch", "options", "head", "trace"}


def is_internal(md_text: str) -> bool:
    m = FRONTMATTER.match(md_text)
    return bool(m and re.search(r"^internal:\s*true\s*$", m.group(1), re.M))


def unescape_pointer(part: str) -> str:
    return part.replace("~1", "/").replace("~0", "~")


def check(errors: list) -> None:
    toc = json.loads((DOCS / "toc.json").read_text(encoding="utf-8"))
    listed = [item["file"] for group in toc for item in group["items"]]
    for file in listed:
        if not (DOCS / file).is_file():
            errors.append(f"docs/toc.json: docs/{file} não existe")

    specs = {}
    for name, path in SPEC_FILES.items():
        try:
            specs[name] = json.loads((ROOT / path).read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{path}: não foi possível ler ({exc})")

    for file in listed:
        md_path = DOCS / file
        if not md_path.is_file():
            continue
        text = md_path.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), 1):
            for match in LINK.finditer(line):
                url = (match.group(1) or match.group(2)).split("#")[0]
                where = f"docs/{file}:{line_no}"
                if not url or re.match(r"^(https?:|mailto:|data:)", url):
                    continue

                ref = re.match(r"^(?:\.\./)*reference/([^/]+)(/.*)?$", url)
                if ref:
                    spec = specs.get(ref.group(1))
                    if spec is None:
                        errors.append(f"{where}: link para spec desconhecida '{ref.group(1)}'")
                        continue
                    parts = [unescape_pointer(p) for p in (ref.group(2) or "").split("/") if p]
                    parts = [p.replace("%7B", "{").replace("%7D", "}") for p in parts]
                    if len(parts) >= 3 and parts[0] == "paths" and parts[2] in METHODS:
                        op = spec.get("paths", {}).get(parts[1], {}).get(parts[2])
                        if op is None:
                            errors.append(f"{where}: {parts[2].upper()} {parts[1]} não existe na spec")
                        elif op.get("x-internal"):
                            errors.append(f"{where}: {parts[2].upper()} {parts[1]} é x-internal e não aparece na referência")
                    continue

                md = re.match(r"^(?:\./)?([^/]+\.md)$", url)
                if md:
                    if md.group(1) not in listed:
                        errors.append(f"{where}: link para '{md.group(1)}', que não está em docs/toc.json")
                    continue

                if url.startswith("../assets/") and not (ROOT / url[3:]).is_file():
                    errors.append(f"{where}: arquivo '{url}' não existe")


REF = re.compile(r'"\$ref":\s*"#/components/([^/"]+)/([^"]+)"')


def component_refs(obj) -> set:
    return {(kind, name) for kind, name in REF.findall(json.dumps(obj))}


def reachable_components(spec: dict) -> set:
    """Componentes alcançáveis a partir de tudo o que não está em components."""
    components = spec.get("components", {})
    rest = {k: v for k, v in spec.items() if k != "components"}
    seen, pending = set(), component_refs(rest)
    while pending:
        item = pending.pop()
        if item in seen:
            continue
        seen.add(item)
        kind, name = item
        pending |= component_refs(components.get(kind, {}).get(name, {}))
    return seen


def strip_internal(spec: dict) -> list:
    """Remove operações x-internal e o que só elas usavam. Devolve o que saiu."""
    removed = []
    used_before = reachable_components(spec)
    tags_before = {t for item in spec.get("paths", {}).values() for op in item.values()
                   if isinstance(op, dict) for t in op.get("tags", [])}

    for path in list(spec.get("paths", {})):
        item = spec["paths"][path]
        for method in [m for m in item if m in METHODS]:
            if item[method].get("x-internal"):
                del item[method]
                removed.append(f"{method.upper()} {path}")
        if not any(m in METHODS for m in item):
            del spec["paths"][path]

    used_after = reachable_components(spec)
    for kind, name in sorted(used_before - used_after):
        spec["components"][kind].pop(name, None)
        removed.append(f"components/{kind}/{name}")

    tags_after = {t for item in spec.get("paths", {}).values() for op in item.values()
                  if isinstance(op, dict) for t in op.get("tags", [])}
    if "tags" in spec:
        empty = (tags_before - tags_after)
        spec["tags"] = [t for t in spec["tags"] if t.get("name") not in empty]
        removed += [f"tag {t}" for t in sorted(empty)]
    return removed


def publish_specs() -> None:
    (OUT / "specs").mkdir()
    for src in sorted((ROOT / "specs").iterdir()):
        if src.name.startswith("."):
            continue
        if src.suffix == ".json":
            spec = json.loads(src.read_text(encoding="utf-8"))
            removed = strip_internal(spec)
            (OUT / "specs" / src.name).write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
            for item in removed:
                print(f"fora da spec publicada (internal): specs/{src.name}: {item}")
        else:
            shutil.copy2(src, OUT / "specs" / src.name)


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in PUBLISH:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, OUT / name, ignore=shutil.ignore_patterns(".DS_Store"))
        elif src.exists():
            shutil.copy2(src, OUT / name)
    publish_specs()
    (OUT / "docs").mkdir()
    shutil.copy2(DOCS / "toc.json", OUT / "docs" / "toc.json")
    for md in sorted(DOCS.glob("*.md")):
        if is_internal(md.read_text(encoding="utf-8")):
            print(f"fora do site (internal): docs/{md.name}")
            continue
        shutil.copy2(md, OUT / "docs" / md.name)


def main() -> int:
    errors: list = []
    check(errors)
    if errors:
        print(f"{len(errors)} problema(s) nos guias:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("Guias ok.")
    if "--check" not in sys.argv:
        build()
        print(f"Site montado em {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
