"""Compare the shipped desktop game and every streamed file with the signed Quest APK."""

import argparse
import base64
import gzip
import hashlib
import json
import zipfile
from pathlib import Path


def manifest(path):
    text = path.read_text(encoding="utf-8")
    marker = "window.BELLWAKE="
    data, end = json.JSONDecoder().raw_decode(text, text.index(marker) + len(marker))
    shell = text[: text.index(marker) + len(marker)] + text[end:]
    for hook in ("bellStand", "bellProbe", "bellTravel"):
        if hook in shell:
            raise ValueError(f"Debug hook {hook} in {path.name}")
    return data, shell


def verify(directory):
    desktop, desktop_shell = manifest(directory / "Bellwake.html")
    archive = desktop.pop("pilgrimArchive")
    desktop.update(
        json.loads(gzip.decompress(base64.b64decode(archive, validate=True)))
    )
    stream, stream_shell = manifest(directory / "index.html")
    assert desktop_shell == stream_shell, "Desktop and streamed pages contain different game code or UI"
    assert desktop.pop("streamed") is False and stream.pop("streamed") is True
    packaged = set()
    with zipfile.ZipFile(directory / "Wizzard-Bellwake-WebXR.apk") as apk:
        assert apk.read("assets/index.html") == (directory / "index.html").read_bytes()

        def compare(a, b, key):
            if isinstance(a, dict):
                assert a.keys() == b.keys(), key
                for name in a:
                    compare(a[name], b[name], key + "/" + name)
            elif isinstance(a, list):
                assert len(a) == len(b), key
                for index, (left, right) in enumerate(zip(a, b)):
                    compare(left, right, key + "/" + str(index))
            elif isinstance(a, str) and a.startswith("assets/"):
                payload = (directory / a).read_bytes()
                assert "-" + hashlib.sha256(payload).hexdigest()[:12] + "." in a, a
                decoded = base64.b85decode(b[4:].replace(":", "<")) if b.startswith("~85:") else base64.b64decode(b, validate=True)
                assert (
                    decoded
                    == payload
                    == apk.read("assets/" + a)
                ), key
                packaged.add(a)
            else:
                assert a == b, key

        compare(stream, desktop, "")
        assert {p for p in apk.namelist() if p.startswith("assets/assets/")} == {
            "assets/" + p for p in packaged
        }
    print(
        f"All {len(packaged)} fingerprinted assets and all game data match across three editions."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[3] / "Play",
    )
    verify(parser.parse_args().directory)
