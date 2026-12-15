"""Read-only native NTFS hashing; no compiler, Git or production mutations."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, sys

T = Path(__file__).resolve().parents[1]
R = Path(sys.argv[1]).resolve()
M = json.loads((T / "experiments/game_color_callbacks_1515f338_match_manifest.json").read_bytes())
A = R / M["build"]
B = A / "baseline"
PFX = chr(92) * 2 + "?" + chr(92)


def sha(path):
    path = path.resolve()
    literal = Path(str(path) if str(path).startswith(PFX) else PFX + str(path))
    h = hashlib.sha256()
    with literal.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def check(item):
    root, name, allowed = item
    assert not Path(name).is_absolute() and ".." not in Path(name).parts
    p = root / name
    literal = Path(str(p) if str(p).startswith(PFX) else PFX + str(p))
    actual = sha(p) if literal.exists() else None
    assert actual in allowed, ("Input drift", str(p), actual)


assert sha(B / "fingerprints.json") == M["baseline_SHA256"]
pins = json.loads((B / "fingerprints.json").read_bytes())
M["frozen_inputs"] = {n: pins["inputs"][n] for n in pins["copies"]}
M["live_inputs"] = {
    n: [h]
    for n, h in pins["inputs"].items()
    if n.startswith(("conker/", "ido/", "tools/")) and not n.startswith("conker/build/")
}
for n, d in M["selected"].items():
    M["live_inputs"][n].append(d)
rows = [(B, n, [d]) for n, d in M["frozen_inputs"].items()]
rows += [(R, n, a) for n, a in M["live_inputs"].items()]
rows += [(R, n, [d]) for n, d in M["compiler_context_inputs"].items()]
rows += [(T, n, [d]) for n, d in M["task_files"].items()]
seal = json.loads((A / "task-seal-v23.json").read_bytes())
rows += [(T, n, [d]) for n, d in seal.items()]
with ThreadPoolExecutor(max_workers=8) as pool:
    for _ in pool.map(check, rows):
        pass
print(
    json.dumps(
        dict(
            passed=True,
            frozen=len(M["frozen_inputs"]),
            live=len(M["live_inputs"]),
            task_files=len(seal),
            native_workers=8,
        )
    ),
    flush=True,
)
