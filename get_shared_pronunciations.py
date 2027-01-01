"""Use the shared pronunciation list from podcast-toolkit for this recording.

Usage: python get_shared_pronunciations.py LOCAL_LIST.json
Downloads the shared list, checks it, and puts it in place of the local copy for this run only.
If it can't be downloaded or fails a check, the local copy is left alone and recording continues.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/alfduck77/podcast-toolkit/main/pronunciation.json"
SOUNDS = re.compile(r"[AIOWYaeiouæɑɒɔəɛɜɪʊʌᵻᵊbdfhjklmnpstvwzðŋɡɹʃʒθʤʧɾʔˈˌ ]+")


def check(text, local):
    """Return the parsed list, or raise ValueError saying what is wrong with it."""
    words = json.loads(text)
    if not isinstance(words, dict) or len(words) < len(local) / 2:
        raise ValueError("it is missing many of the words in the local copy")
    for word, entry in words.items():
        if not word.strip() or re.search(r"[\[\]()/\n]", word):
            raise ValueError(f"bad word {word!r}")
        sounds = entry.get("phonemes") if isinstance(entry, dict) else None
        if not isinstance(sounds, str) or not SOUNDS.fullmatch(sounds) or not sounds.strip():
            raise ValueError(f"bad sounds for {word!r}")
    return words


def download(url, tries=3):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                return response.read().decode("utf-8")
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 ** attempt)


def main(path, url=URL):
    path = Path(path)
    local = json.loads(path.read_text(encoding="utf-8"))
    try:
        text = download(url)
        words = check(text, local)
    except Exception as error:
        print(f"::warning::Using this show's own pronunciation list. Shared list not used: {error}")
        return False
    path.write_text(text, encoding="utf-8")
    print(f"Using the shared pronunciation list ({len(words)} words).")
    return True


if __name__ == "__main__":
    main(*sys.argv[1:])
