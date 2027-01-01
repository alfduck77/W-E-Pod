# W-E-Pod

An on-demand news podcast for Pocket Casts. The feed is at
https://alfduck77.github.io/W-E-Pod/feed.xml after the first successful deployment.
The feed includes the most recent eight episodes and requests exclusion from Apple Podcasts and the Pocket Casts public directory.
Anyone with the URL can open it.

## Make an episode

Before writing, read RULES.md in [podcast-toolkit](https://github.com/alfduck77/podcast-toolkit). Those rules apply to every episode. This page covers what is particular to W-E-Pod.

Attach the newspaper and newsletters in ChatGPT and ask for a W-E-Pod episode.
Use the Journal’s 10-Point to spot promising stories. Scan the full Journal and
the other supplied newsletters for leads of their own. For a story in the print
edition, read the full article and any continuation before scripting. Use its
specific reporting, such as what changed, who made the decision and who is affected.
When Greg Ip’s WSJ Economics is included, consider his lead analysis and items from
“What I’m Following” separately, and attribute his interpretation in the narration.
Use DealBook and The Economist for supplemental reporting when available. Combine
duplicate coverage and distinguish reporting, analysis, allegations and open questions.
Close with the Journal’s front-page A-hed when requested and available. Let the
scenes and details carry that segment. Write for one narrator and use dates and
spoken forms of abbreviations. Lead with concrete reporting and attribute analysis.

Link every source to the article's own web page. Online headlines often differ from
print headlines, so search by the subject, people and writer, and open the page to confirm
it is the same story. If you can't find a page, stop and ask for the link. Publishing stops
before recording if any link is a search page or any story has no article link, and the
error lists each one to fix. To fix links in a published episode, correct its JSON file and
publish that date again. The recording is reused.
Store the original script and clean show-note links in `episodes/YYYY-MM-DD.json`.
The pilot is an example of the format. Source attachments stay off GitHub.
A regular edition can cover roughly 18 distinct stories in about 30 minutes.
Use shorter segments for additional breadth and give the strongest stories more
space. For a shorter edition, set an optional whole-number `target_minutes` in
the script JSON, as shown in the December 6 edition. Liam speaks roughly 188–190 words per minute in observed renders. Plan script length
from natural pacing (about 5,600 words for 30 minutes, depending on pauses).
The target is advisory: preserve native speed (1.0), do not stretch or compress
audio to hit an arbitrary duration. Keep loudness normalization and measured RSS duration. Confirm
facts independently where available and use public links in show notes.

To publish on demand, open **Actions → Publish W-E-Pod → Run workflow** and enter
the episode date. The other entry point is a commit to `publish-request.json`
with the episode date and a unique request label. Enable GitHub Actions as the
Pages source before the first run. Allow an empty feed only on the first
deployment. Existing episodes and stable GUIDs are recovered from the live
feed. A rerun of a published date reuses its current MP3.

The build uses Kokoro's Liam voice and records the MP3’s measured duration and
byte count in RSS. A complete episode that misses its target by more than three minutes
publishes with a duration warning. A recording outside 60 to 150 percent of the length its script implies is not published. The completed MP3 is available for 14 days under
**Artifacts → episode-mp3** on the workflow run, including if Pages deployment
fails. An incomplete render or a failed feed check stops deployment.

## Pronunciation and spoken text

`pronunciation_overrides.json` is a backup copy. Each recording downloads the shared list from podcast-toolkit, and uses this copy only if that list can't be reached or has an error. Make changes in podcast-toolkit.

Rules that depend on context, such as dates, money and "AI" as two letters, are in `speech_prep.py`. They change only the text sent to the voice. The written script and source links stay as they are, and the am_liam voice stays at normal speed. ERA is read as separate letters, and Notre Dame uses the listener's preferred American pronunciation everywhere.

Run `python -m unittest -v test_speech_prep test_podcast` for the offline tests.
