"""Render a sourced episode and stage a validated GitHub Pages feed."""

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import wave
import xml.etree.ElementTree as ET
from datetime import date, datetime, time as clock
from email.utils import format_datetime, parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from speech_prep import prepare_speech

ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM = "http://www.w3.org/2005/Atom"
DESCRIPTION = "An on-demand briefing on business, world news and the stories behind the headlines."
RATE = 24_000
RETENTION = 8
DEFAULT_TARGET_MINUTES = 30
DURATION_TOLERANCE_MINUTES = 3
WORDS_PER_MINUTE = 175          # measured across eight December episodes, pauses included
LENGTH_RANGE = (0.60, 1.50)     # publish only if the audio is 60-150% of the length the script implies
SEARCH_SITES = re.compile(r"(?:(?:www|news)\.google\.[a-z.]+|(?:www\.)?bing\.com|(?:www\.|html\.)?duckduckgo\.com|search\.yahoo\.com)")
ET.register_namespace("itunes", ITUNES)
ET.register_namespace("atom", ATOM)


def fetch(url, destination, allow_missing=False):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent": "W-E-Pod publisher"}), timeout=35) as response:
                if response.url != url:
                    raise ValueError(f"Unexpected redirect for {url}: {response.url}")
                with destination.open("wb") as output:
                    shutil.copyfileobj(response, output)
            return True
        except (HTTPError, URLError, TimeoutError) as error:
            if isinstance(error, HTTPError) and error.code == 404 and allow_missing:
                return False
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def link_problems(data):
    """List every story whose links don't lead to an article."""
    problems = []
    for number, story in enumerate(data["stories"], 1):
        usable = flagged = 0
        for source in story["sources"]:
            url = urlsplit(source["url"])
            if SEARCH_SITES.fullmatch(url.hostname or "") or "search" in url.path.strip("/").split("/"):
                problems.append(f"Story {number}, {story['title']}: {source['label']} links to a search page.")
                flagged += 1
            elif url.path.strip("/"):
                usable += 1
        if not usable and not flagged:
            problems.append(f"Story {number}, {story['title']}: no link to an article.")
    return problems


def input_episode(episode):
    parsed = date.fromisoformat(episode)
    if parsed.isoformat() != episode:
        raise ValueError("Episode must be YYYY-MM-DD.")
    data = json.loads(Path(f"episodes/{episode}.json").read_text())
    for field in ("title", "summary", "intro", "outro"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"Missing episode {field}.")
    target_minutes = data.get("target_minutes", DEFAULT_TARGET_MINUTES)
    if type(target_minutes) is not int or not 10 <= target_minutes <= 60:
        raise ValueError("target_minutes must be a whole number from 10 to 60.")
    stories = data["stories"]
    if not 10 <= len(stories) <= 35:
        raise ValueError("Use 10 to 35 stories.")
    titles = [story["title"].strip().casefold() for story in stories]
    if any(not title for title in titles) or len(set(titles)) != len(titles):
        raise ValueError("Story titles must be distinct and nonempty.")
    for story in stories:
        if not story["narration"].strip() or not story["sources"]:
            raise ValueError(f"Add narration and sources to {story['title']}.")
        for source in story["sources"]:
            url = urlsplit(source["url"])
            if url.scheme != "https" or not url.hostname or url.username or not source["label"].strip():
                raise ValueError(f"Invalid public source for {story['title']}.")
    problems = link_problems(data)
    if problems:
        raise ValueError("Not recorded, because these source links need fixing. Replace each one with the "
                         "article's own web page, then publish again:\n" + "\n".join(problems))
    total_words = len(" ".join(speech_blocks(data)).split())
    print(f"Validated {len(stories)} stories and {total_words:,} words for a {target_minutes}-minute target.", flush=True)
    return data


def speech_blocks(data):
    return [data["intro"], *(story["narration"] for story in data["stories"]), data["outro"]]


def check_length(data, seconds):
    """Stop if the recording is far shorter (cut off) or longer (garbled) than its script."""
    words = len(" ".join(speech_blocks(data)).split())
    expected = words / WORDS_PER_MINUTE * 60
    low, high = (expected * limit for limit in LENGTH_RANGE)
    print(f"Length check: {words:,} words, expected about {expected / 60:.1f} minutes, got {seconds / 60:.1f}.", flush=True)
    if not low <= seconds <= high:
        raise ValueError(f"The recording is {seconds / 60:.1f} minutes, but its script should take about "
                         f"{expected / 60:.1f}. Not publishing.")


def duration(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True)
    return round(float(result))


def render(data, target, directory):
    import numpy as np
    import torch
    from kokoro import KPipeline

    torch.set_num_threads(min(4, os.cpu_count() or 1))
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    raw_audio = directory / "narration.wav"
    with wave.open(str(raw_audio), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for index, block in enumerate(speech_blocks(data)):
            for paragraph in block.split("\n\n"):
                if not paragraph.strip():
                    continue
                rendered = False
                for _, _, samples in pipeline(prepare_speech(paragraph), voice="am_liam", speed=1.0):
                    if samples is None or not samples.numel():
                        continue
                    values = samples.detach().cpu().numpy()
                    if not np.isfinite(values).all():
                        raise ValueError(f"Invalid audio in segment {index + 1}.")
                    audio.writeframes((np.clip(values, -1.0, 1.0) * 32767).astype("<i2").tobytes())
                    rendered = True
                if not rendered:
                    raise ValueError(f"No audio in segment {index + 1}.")
                audio.writeframes(bytes(int(RATE * 0.2) * 2))
            audio.writeframes(bytes(int(RATE * 0.5) * 2))
            print(f"Rendered segment {index + 1}.", flush=True)

    natural = duration(raw_audio)
    target_minutes = data.get("target_minutes", DEFAULT_TARGET_MINUTES)
    print(f"Natural narration: {natural} seconds. Preserving native speaking speed.", flush=True)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(raw_audio),
        "-af", "loudnorm=I=-19:TP=-2:LRA=7",
        "-ar", str(RATE), "-ac", "1", "-codec:a", "libmp3lame", "-b:a", "64k", str(target),
    ], check=True)
    seconds = duration(target)
    if seconds <= 0 or target.stat().st_size <= 0:
        raise ValueError("The MP3 is empty or has an invalid duration.")
    if abs(seconds - target_minutes * 60) > DURATION_TOLERANCE_MINUTES * 60:
        lower = target_minutes - DURATION_TOLERANCE_MINUTES
        upper = target_minutes + DURATION_TOLERANCE_MINUTES
        print(f"::warning::Episode duration is {seconds // 60}:{seconds % 60:02d}. Target range is {lower} to {upper} minutes.")
    print(f"Validated MP3: {seconds // 60}:{seconds % 60:02d}, {target.stat().st_size:,} bytes.")
    return seconds


def feed_channel(site_url):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    for tag, value in {
        "title": "W-E-Pod", "link": site_url + "/", "description": DESCRIPTION,
        "language": "en-us", f"{{{ITUNES}}}block": "yes", f"{{{ITUNES}}}explicit": "false",
    }.items():
        ET.SubElement(channel, tag).text = value
    ET.SubElement(channel, f"{{{ATOM}}}link", href=site_url + "/feed.xml",
                  rel="self", type="application/rss+xml")
    return rss, channel


def source_link(source):
    label = html.escape(source["label"].replace(" — ", ": "))
    return f'<a href="{html.escape(source["url"], quote=True)}">{label}</a>'


def episode_notes(data):
    notes = ["<p>" + html.escape(data["summary"]) + "</p>", "<ol>"]
    for story in data["stories"]:
        sources = "; ".join(source_link(source) for source in story["sources"])
        title = html.escape(story["title"].replace(" — ", ": "))
        notes.append(f"<li>{title} ({sources})</li>")
    notes.append("</ol>")
    return "".join(notes)


def make_item(channel, data, episode, site_url, audio, seconds):
    item = ET.SubElement(channel, "item")
    link = f"{site_url}/episodes/{episode}.mp3"
    published = datetime.combine(date.fromisoformat(episode), clock(7), ZoneInfo("America/Chicago"))
    for tag, value in {
        "title": data["title"], "link": link, "pubDate": format_datetime(published),
        "description": episode_notes(data), f"{{{ITUNES}}}duration": str(seconds),
        f"{{{ITUNES}}}block": "yes",
    }.items():
        ET.SubElement(item, tag).text = value
    ET.SubElement(item, "guid", isPermaLink="true").text = link
    ET.SubElement(item, "enclosure", url=link, type="audio/mpeg", length=str(audio.stat().st_size))
    return item


def enclosure(item, site_url):
    audio = item.find("enclosure")
    if audio is None or audio.get("type") != "audio/mpeg":
        raise ValueError("Invalid RSS enclosure.")
    url = audio.attrib["url"]
    if not re.fullmatch(re.escape(site_url) + r"/episodes/\d{4}-\d{2}-\d{2}\.mp3", url):
        raise ValueError(f"Unexpected episode URL: {url}")
    if item.findtext("guid") != url or int(audio.attrib["length"]) <= 0:
        raise ValueError("Invalid episode GUID or audio size.")
    if int(item.findtext(f"{{{ITUNES}}}duration", "0")) <= 0:
        raise ValueError("Episode duration is missing or invalid.")
    return url, int(audio.attrib["length"])


def stage(episode, site_url, first_episode, renderer=render):
    data = input_episode(episode)
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._-]+", site_url):
        raise ValueError("Expected the HTTPS GitHub Pages project URL.")
    output = Path("site")
    if output.exists():
        raise FileExistsError("Remove the existing local site directory before building.")
    with tempfile.TemporaryDirectory(dir=".") as temp:
        directory = Path(temp)
        previous_feed = directory / "previous.xml"
        previous = []
        if fetch(site_url + "/feed.xml", previous_feed, allow_missing=first_episode):
            previous = ET.parse(previous_feed).findall("./channel/item")
            if not previous:
                raise ValueError("Live feed contained no episodes. Deployment halted.")
        rss, channel = feed_channel(site_url)
        staged = directory / "site"
        media = staged / "episodes"
        media.mkdir(parents=True)
        new = media / f"{episode}.mp3"
        expected = f"{site_url}/episodes/{new.name}"
        items = {}
        for item in previous:
            url, _ = enclosure(item, site_url)
            if url in items:
                raise ValueError(f"Duplicate enclosure in feed: {url}")
            items[url] = item
        if expected not in items:
            seconds = renderer(data, new, directory)
            check_length(data, seconds)
            items[expected] = make_item(channel, data, episode, site_url, new, seconds)
        keep = sorted(items.values(), key=lambda item: parsedate_to_datetime(item.findtext("pubDate")),
                      reverse=True)[:RETENTION]
        if items[expected] not in keep:
            raise ValueError("Requested episode predates the retained feed.")
        for item in channel.findall("item"):
            channel.remove(item)
        channel.extend(keep)
        step_output = os.environ.get("GITHUB_OUTPUT")
        current_item = items[expected]
        current_item.find("description").text = episode_notes(data)
        for item in [current_item, *(item for item in keep if item is not current_item)]:
            url, size = enclosure(item, site_url)
            destination = media / url.rsplit("/", 1)[1]
            if not destination.exists():
                fetch(url, destination)
            if destination.stat().st_size != size:
                raise ValueError(f"Enclosure byte count mismatch for {url}.")
            if item is current_item and step_output:
                preview = Path("episode-preview") / new.name
                preview.parent.mkdir(exist_ok=True)
                shutil.copyfile(destination, preview)
                with open(step_output, "a") as report:
                    report.write(f"audio={preview}\n")
        ET.indent(rss)
        ET.ElementTree(rss).write(staged / "feed.xml", encoding="utf-8", xml_declaration=True)
        (staged / ".nojekyll").touch()
        (staged / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
        (staged / "index.html").write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="robots" content="noindex,nofollow"><title>W-E-Pod</title>'
            '<h1>W-E-Pod</h1><p><a href="feed.xml">Podcast RSS feed</a></p></html>\n'
        )
        staged.rename(output)
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a") as report:
                report.write(f"### Episode {episode}\n\n{len(keep)} episodes staged. Feed: {site_url}/feed.xml\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-url", default="")
    parser.add_argument("--check", action="store_true", help="check the script and its links, then stop")
    parser.add_argument("--episode", default="")
    parser.add_argument("--first-episode", default="")
    args = parser.parse_args()
    if args.episode:
        episode = args.episode
        first = args.first_episode.lower() == "true"
    else:
        request = json.loads(Path("publish-request.json").read_text())
        episode, first = request["episode"], request.get("first_episode") is True
    if args.check:
        try:
            input_episode(episode)
        except ValueError as error:
            raise SystemExit(f"::error::{error}".replace("\n", "%0A"))
        return
    stage(episode, args.site_url.rstrip("/"), first)


if __name__ == "__main__":
    main()
