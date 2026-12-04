import json
import re
import subprocess
from pathlib import Path

SVGSHOT = Path(__file__).with_name("svgshot.js")
MAGIC = {b"\x89PNG": "png", b"\xff\xd8\xff": "jpg", b"GIF8": "gif", b"<svg": "svg", b"<?xm": "svg", b"RIFF": "webp"}


def local_name(pid: str, fig: dict) -> str:
    return f"{pid}_{re.sub(r'[^\w.-]', '_', fig['svg_id'])}.png"


def is_image(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size == 0:
        return False
    head = path.read_bytes()[:64].lstrip()
    return any(head.startswith(m) for m in MAGIC) or b"<svg" in path.read_bytes()[:2048]


def fetch(stars: dict[str, dict], folder: Path) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    failed, shots = [], []
    for pid, out in stars.items():
        for fig in out.get("figures") or []:
            if not fig.get("svg_id"):
                continue
            path = folder / local_name(pid, fig)
            if not is_image(path):
                shots.append({"page": fig["src"], "id": fig["svg_id"], "out": str(path)})
    if shots:
        result = subprocess.run(["node", str(SVGSHOT)], input=json.dumps(shots), text=True, capture_output=True)
        if result.returncode:
            failed.append(f"svgshot failed: {result.stderr[-300:]}")
        for shot in shots:
            if not is_image(Path(shot["out"])):
                failed.append(f"{shot['page']}#{shot['id']}")
    return failed
