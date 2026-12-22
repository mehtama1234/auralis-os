#!/usr/bin/env python3
"""Write chunk lists of at most 250 publish/ files (root index.html excluded): chunks.py OUT_DIR"""
import json, sys
from pathlib import Path
pub = Path(__file__).resolve().parents[2] / "publish"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for old in out.glob("chunk*.json"): old.unlink()
files = sorted(p.name for p in pub.iterdir() if p.name != "index.html")
for i in range(0, len(files), 250):
    rows = [{"path": f, **({"contentType": "text/plain"} if f.endswith(".vtt") else {})} for f in files[i:i + 250]]
    (out / f"chunk{i // 250 + 1}.json").write_text(json.dumps(rows, indent=1) + "\n")
print(len(files), "files in", (len(files) + 249) // 250, "chunks")
