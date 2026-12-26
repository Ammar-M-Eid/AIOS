"""Offline structural index. Print to stdout and keep generated graphs local."""
import argparse
import hashlib
import subprocess
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--check", action="store_true")
mode.add_argument("--refresh", action="store_true")
args = parser.parse_args()
out = Path("graph.local.json")
paths = sorted(Path(f) for f in subprocess.check_output(
    ["git", "ls-files", "-z"], encoding="utf8").split("\0") if f)
paths = [p for p in paths if p.suffix in {
    ".py", ".rs", ".md", ".sql", ".mmd", ".puml", ".html", ".sh", ".ps1",
    ".template", ".yml", ".toml", ".service", ".json", ".csv"
} and not p.is_symlink() and p.is_file()]
digest = hashlib.sha256()
for p in paths:
    digest.update(p.as_posix().encode() + b"\0")
    digest.update(hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).digest())
stamp = digest.hexdigest()
if args.check:
    if not out.exists() or json.loads(out.read_text(encoding="utf8")).get("sha256") != stamp:
        raise SystemExit("Missing or stale index. Run python tools/local_graph.py --refresh")
    print("Current", stamp)
    raise SystemExit()

from graphify.extract import extract_python, extract_rust

nodes, edges = {}, []
for path in paths:
    fn = {".py": extract_python, ".rs": extract_rust}.get(path.suffix)
    if fn:
        graph = fn(path)
        for node in graph["nodes"]:
            nodes[node["id"]] = node
        edges.extend(graph["edges"])

# Preserve unresolved imports as references, without asserting local definitions.
for edge in edges:
    for key in ("source", "target"):
        ref = edge[key]
        nodes.setdefault(ref, dict(id=ref, label=ref, file_type="unresolved",
                                   source_file="", source_location=""))

sources = paths
known = {p.resolve(): p.as_posix() for p in sources}
links = []
for path in sorted(sources):
    if path.suffix == ".md":
        for ref in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf8")):
            if ":" not in ref and (target := (path.parent / ref).resolve()) in known:
                links.append([path.as_posix(), known[target]])
data = json.dumps(dict(sha256=stamp, nodes=list(nodes.values()), edges=edges,
                      source_index=sorted(known.values()), document_links=links))
if args.refresh:
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(data, encoding="utf8")
    tmp.replace(out)
    print(len(nodes), "nodes", len(edges), "edges", len(paths), "sources", len(links), "links")
else:
    print(data)
