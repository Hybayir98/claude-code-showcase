"""Optional: confirm the published source documents are still the ones transcribed (needs network)."""
import hashlib
import sys
from urllib.request import Request, urlopen

import pandas as pd

from config import SOURCES_CSV


def main() -> int:
    changed = 0
    for source in pd.read_csv(SOURCES_CSV).itertuples():
        request = Request(source.url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=60) as response:
            matches = hashlib.sha256(response.read()).hexdigest() == source.sha256
        changed += not matches
        print(f"{'OK     ' if matches else 'CHANGED'} {source.source_id}  {source.url}")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
