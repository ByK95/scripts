"""List what is in a HAR, or take files out of it.

har_extract page.har                 list everything
har_extract page.har glb png jpg     save these types
har_extract page.har all             save everything
"""
import base64, json, re, sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

STARTS = [(b"glTF", "glb"), (b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpg"), (b"GIF8", "gif"), (b"%PDF", "pdf"),
          (b"PK\x03\x04", "zip"), (b"OggS", "ogg"), (b"ID3", "mp3"), (b"wOF2", "woff2"), (b"Kaydara FBX", "fbx")]
TYPES = {"text/html": "html", "text/css": "css", "application/json": "json", "image/svg+xml": "svg",
         "text/javascript": "js", "application/javascript": "js", "text/plain": "txt"}

def kind(data, mime, name):
    """What the file really is: its first bytes, else what the server said, else its name."""
    for start, ext in STARTS:
        if data.startswith(start):
            return ext
    if data[:4] == b"RIFF":
        return {b"WEBP": "webp", b"WAVE": "wav"}.get(data[8:12], "riff")
    if data[4:8] == b"ftyp":
        return "avif" if data[8:12] == b"avif" else "mp4"
    return TYPES.get(mime.split(";")[0].strip()) or re.sub(r"\W", "", Path(name).suffix.lower()) or "bin"

if len(sys.argv) < 2:
    sys.exit(__doc__)
sys.stdout.reconfigure(errors="replace")            # a strange letter in a name must not stop it

har = Path(sys.argv[1])
wanted = {w.lower().lstrip(".") for w in sys.argv[2:]}
out = har.with_name(har.stem + "_files")
entries = json.loads(har.read_text(encoding="utf-8-sig"))["log"]["entries"]

for number, entry in enumerate(entries, 1):
    content = entry["response"].get("content", {})
    text = content.get("text") or ""
    data = base64.b64decode(text) if content.get("encoding") == "base64" else text.encode("utf-8")
    name = unquote(urlsplit(entry["request"]["url"]).path).split("/")[-1]      # without what follows the ?
    ext = kind(data, content.get("mimeType", ""), name) if data else "-"
    note = "" if data else "  (content was not saved)"
    if data and (ext in wanted or "all" in wanted):
        out.mkdir(exist_ok=True)
        safe = re.sub(r"[^\w.-]", "_", Path(name).stem)[:80] or "file"
        file = out / f"{number:03}_{safe}.{ext}"
        file.write_bytes(data)
        note = f"  -> {file.name}"
    print(f"{number:4}  {ext:6}{len(data) / 1e6:8.2f} MB  {name[:60]}{note}")
