"""Offline structural index. Print to stdout and keep generated graphs local."""
import json
import re
from pathlib import Path

from graphify.extract import extract_python, extract_rust

nodes, edges = {}, []
for folder in ("gp1_demo", "tests", "tools", "actuator/src"):
    for path in sorted(Path(folder).iterdir()):
        fn = {".py": extract_python, ".rs": extract_rust}.get(path.suffix)
        if fn and path.is_file() and not path.is_symlink():
            graph = fn(path)
            for node in graph["nodes"]:
                nodes[node["id"]] = node
            edges.extend(graph["edges"])

# Preserve source-level links separately from Graphify AST relations.
sources = [p for root in ("documentation", "ai-context") for p in Path(root).rglob("*")
           if p.suffix in {".md", ".sql", ".mmd", ".puml"} and not p.is_symlink()]
known = {p.resolve(): p.as_posix() for p in sources}
links = []
for path in sorted(sources):
    if path.suffix == ".md":
        for ref in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf8")):
            if ":" not in ref and (target := (path.parent / ref).resolve()) in known:
                links.append([path.as_posix(), known[target]])
print(json.dumps(dict(nodes=list(nodes.values()), edges=edges,
                      source_index=sorted(known.values()), document_links=links)))
