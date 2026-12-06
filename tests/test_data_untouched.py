import hashlib
from pathlib import Path


def test_supplied_files_match_recorded_sha256():
    root = Path(__file__).resolve().parents[1]
    sums = root / "data" / "SHA256SUMS"
    for line in sums.read_text(encoding="utf-8").splitlines():
        expected, relative = line.split(maxsplit=1)
        actual = hashlib.sha256((root / relative).read_bytes()).hexdigest()
        assert actual == expected, f"supplied file changed: {relative}"