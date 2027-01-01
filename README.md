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

Link each source to the article when you can find it. Otherwise use a Google search link for
the story. Never hold an episode for a link.
Store the original script and clean show-note links in `episodes/YYYY-MM-DD.json`.
For a second episode on the same date, or a redone one, use `YYYY-MM-DD-v2` (then `-v3`).
The pilot is an example of the format. Source attachments stay off GitHub.
A regular edition can cover roughly 18 distinct stories in about 30 minutes.
Use shorter segments for additional breadth and give the strongest stories more
space. For a shorter edition, set an optional whole-number `target_minutes` in
the script JSON, as shown in the December 6 edition. Liam averages about 175 words
per minute, pauses included, so plan about 5,250 words for 30 minutes.
The target is advisory. Confirm
facts independently where available and use public links in show notes.

To publish on demand, open **Actions → Publish W-E-Pod → Run workflow** and enter
the episode date. The other entry point is a commit to `publish-request.json`
with the episode date and a unique request label. A rerun of a published date
keeps its current recording.

Recording and publishing are done by [podcast-toolkit](https://github.com/alfduck77/podcast-toolkit).
A complete episode that misses its target by more than three minutes publishes with
a warning. A recording outside 60 to 150 percent of the length its script implies is
not published. The completed MP3 is available for 14 days under
**Artifacts → new-episode-audio** on the workflow run.

## Settings and pronunciation

`show.json` holds the voice, pauses, usual length, and the feed's name, description and address.

Pronunciations are in podcast-toolkit's `pronunciation.json`. Change them there, once, for every show.
Do not change pronunciations while making an episode.
