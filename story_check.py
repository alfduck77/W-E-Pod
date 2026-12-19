"""Check story ownership and reviewed text before rendering any audio."""
import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

START = "2026-12-20"


def words(text):
    return re.findall(r"[a-z0-9]+", text.casefold())


def contains(text, phrase):
    return (" " + " ".join(words(phrase)) + " ") in (" " + " ".join(words(text)) + " ")


def digest(story):
    payload = json.dumps([story["title"], story["narration"]], ensure_ascii=False,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def check(data, require_review=True):
    errors = []
    stories = data.get("stories", [])
    if not stories:
        return ["No stories found."]
    titles = [s.get("title", "") for s in stories]
    if len(set(t.casefold().strip() for t in titles)) != len(titles):
        errors.append("Duplicate story titles.")
    topics = []
    for i, story in enumerate(stories):
        review = story.get("review", {})
        anchors = review.get("topics", [])
        if not isinstance(anchors, list) or any(not isinstance(t, str) or not words(t) for t in anchors):
            anchors = []
        topics.append(anchors)
        if require_review:
            if len(anchors) < 2:
                errors.append(f"{titles[i]}: supply at least two specific topic phrases.")
            if review.get("approved") is not True:
                errors.append(f"{titles[i]}: final story review has not been approved.")
            if review.get("sha256") != digest(story):
                errors.append(f"{titles[i]}: missing or stale final review hash.")
        if anchors and not any(contains(" ".join(sentences(story.get("narration", ""))[:2]), t) for t in anchors):
            errors.append(f"{titles[i]}: opening does not identify its assigned topic.")
    owners = defaultdict(set)
    for i, anchors in enumerate(topics):
        for anchor in anchors:
            owners[" ".join(words(anchor))].add(i)
    specific = [[t for t in anchors if len(owners[" ".join(words(t))]) == 1]
                for anchors in topics]
    if require_review:
        for i, anchors in enumerate(specific):
            if len(set(" ".join(words(t)) for t in anchors)) < 2:
                errors.append(f"{titles[i]}: provide two topic phrases unique to this episode.")
    grams = defaultdict(set)
    for i, story in enumerate(stories):
        narration = story.get("narration", "")
        tokens = words(narration)
        for j in range(max(0, len(tokens) - 8)):
            grams[tuple(tokens[j:j+9])].add(i)
        own = specific[i]
        allowed = story.get("review", {}).get("allowed_cross_references", [])
        for sentence in sentences(narration):
            for k, foreign in enumerate(topics):
                if k == i or titles[k] in allowed:
                    continue
                matches = [t for t in specific[k] if contains(sentence, t)
                           and not any(contains(t, a) or contains(a, t) for a in own)]
                if matches:
                    errors.append(f"{titles[i]}: possible material from {titles[k]} "
                                  f"({', '.join(matches)}): {sentence[:160]}")
                    break
    pairs = set()
    for gram, owners in grams.items():
        if len(owners) > 1:
            for i in owners:
                for k in owners:
                    if i < k and (i, k) not in pairs:
                        pairs.add((i, k))
                        errors.append(f"Repeated nine-word passage in {titles[i]} and {titles[k]}: {' '.join(gram)}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path, nargs="?")
    parser.add_argument("--request", action="store_true", help="Check the requested publication.")
    parser.add_argument("--hashes", action="store_true", help="Print hashes for already reviewed stories.")
    parser.add_argument("--audit", action="store_true", help="Inspect topics without requiring review hashes.")
    args = parser.parse_args()
    path = args.episode
    if args.request:
        import os
        from datetime import date
        episode = os.environ.get("EPISODE", "").strip()
        if not episode:
            episode = json.loads(Path("publish-request.json").read_text(encoding="utf-8"))["episode"]
        if date.fromisoformat(episode).isoformat() != episode:
            parser.error("Invalid episode date.")
        path = Path("episodes") / f"{episode}.json"
        if episode < START:
            print("Historical episode; story review gate applies from", START)
            return
    if path is None:
        parser.error("Provide an episode file or --request.")
    data = json.loads(path.read_text(encoding="utf-8"))
    if args.hashes:
        for story in data["stories"]:
            print(story["title"], digest(story))
        return
    errors = check(data, require_review=not args.audit)
    for error in errors:
        print("ERROR:", error)
    if errors:
        sys.exit(1)
    print(f"Story checks passed for {len(data['stories'])} stories.")


if __name__ == "__main__":
    main()
