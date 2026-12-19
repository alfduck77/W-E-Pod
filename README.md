# W-E-Pod

An on-demand news podcast for Pocket Casts. The feed is at
https://alfduck77.github.io/W-E-Pod/feed.xml after the first successful deployment.
The feed includes the most recent eight episodes and requests exclusion from Apple Podcasts and the Pocket Casts public directory.
Anyone with the URL can open it.

## Make an episode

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
publishes with a duration warning. The completed MP3 is available for 14 days under
**Artifacts → episode-mp3** on the workflow run, including if Pages deployment
fails. An incomplete render or a failed feed check stops deployment.

## Pronunciation and spoken text

Uses the reviewed vendored speech snapshot v0.1.2 from https://github.com/alfduck77/podcast-toolkit/tree/93cd4ccb9d81efb614a07d40f358beabeb743249/speech/v0.1.2 . The validated written script and source links are unchanged. Speech preparation applies only to the narration passed to Kokoro, retains am_liam at native speed, and reads ERA as separate letters and uses the listener's preferred American pronunciation of Notre Dame in every context. Run `python -m unittest -v test_speech_prep` for offline regression tests. Dictionary phonemes were listener-approved in GeminiPod; confirm the voice-specific result in normal listening. Update the toolkit and copy reviewed versions deliberately; no private-repo credential or moving runtime dependency.

## Story review before publishing

Starting December 20, 2026, every new episode must pass the story review gate.
It runs before Kokoro installation in Actions and again inside the publisher.
A failure stops publication before rendering. Historical episodes remain playable.

Write and edit stories by title. After all length changes, read each complete
narration against its title and source, including its final sentences. Check
that every sentence belongs to that story. Never approve a story just because
the word count passes.

Add a `review` object to each story after that review. Example

```json
"review": {
  "topics": ["Optimum", "JPMorgan"],
  "approved": true,
  "sha256": "HASH_FROM_REVIEWED_TEXT",
  "allowed_cross_references": []
}
```

Choose at least two specific phrases used in the opening and narration, unique
to that story where possible. Avoid generic words such as “stocks” or “housing.”
The checker flags references to other stories' topic phrases and repeated
nine-word passages. For an intentional cross-reference, review the passage and
list the other story's exact title in `allowed_cross_references`. This exception
applies to the entire story, so use it sparingly.

Run `python story_check.py episodes/YYYY-MM-DD.json --hashes` to obtain the
title and narration hashes after reviewing the text. Copy each hash into its
own review object and set approved to true only after reading that story.
Any subsequent title or narration edit invalidates its hash and requires
another review. Then run `python story_check.py episodes/YYYY-MM-DD.json`.
Run `python -m unittest -v test_story_check` to test the checker.

The checker is a safeguard, not a semantic fact checker. It cannot detect every
paraphrased topic switch or verify reporting. The final full-story review remains
necessary. `--audit` can inspect an older script with topic phrases supplied in
review objects without requiring approval hashes. No historical audio is changed.
