"""Download the open-access supplementary ZIP cited in references/OPEN_DATA_SOURCES.md."""
from pathlib import Path
import requests
url = "https://ars.els-cdn.com/content/image/1-s2.0-S2352340917302627-mmc2.zip"
target = Path(__file__).resolve().parents[1] / "references" / "Hamdan_Cheaitou_2017_supplementary.zip"
target.parent.mkdir(parents=True, exist_ok=True)
r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
r.raise_for_status()
if not r.content.startswith(b"PK"):
    raise RuntimeError("Publisher response was not a ZIP archive; use the article supplementary-materials page.")
target.write_bytes(r.content)
print(f"Saved {target} ({len(r.content)} bytes)")
