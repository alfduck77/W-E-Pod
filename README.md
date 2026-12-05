# W-E-Pod

An on-demand news podcast for Pocket Casts. The feed is at
https://alfduck77.github.io/W-E-Pod/feed.xml after the first successful deployment.
The feed includes the most recent eight episodes and requests exclusion from Apple Podcasts and the Pocket Casts public directory.
Anyone with the URL can open it.

## Make an episode

Attach the newspaper and newsletters in ChatGPT and ask for a W-E-Pod episode.
Use the Journal’s 10-Point and The Economist’s World in Brief to choose the lead
stories. Use the newspaper for detail, DealBook for business and labor context,
and clean public links for supplemental reporting. Combine duplicate coverage
and distinguish reported developments, analysis, allegations and open questions.
Close with the Journal’s front-page A-hed where available. Write for one narrator
and use dates and spoken forms of abbreviations in the narration.

Store the original script and clean show-note links in `episodes/YYYY-MM-DD.json`.
The pilot is an example of the format. Source attachments stay off GitHub.
Check that the script contains 10 to 15 distinct stories and aims for about 4,000
to 4,500 words. The first Liam render spoke roughly 190 words per minute before
pacing adjustment. The build measures the unprocessed narration and uses
pitch-preserving tempo adjustment to aim for 30 minutes. Confirm facts
independently where available and avoid recipient-specific
newsletter links in show notes.

To publish on demand, open **Actions → Publish W-E-Pod → Run workflow** and enter
the episode date. The other entry point is a commit to `publish-request.json`
with the episode date and a unique request label. Enable GitHub Actions as the
Pages source before the first run. Allow an empty feed only on the first
deployment. Existing episodes and stable GUIDs are recovered from the live
feed. A rerun of a published date reuses its current MP3.

The build uses Kokoro's Liam voice and records the MP3’s measured duration and
byte count in RSS. A complete episode outside the 27–33 minute target publishes
with a duration warning. The completed MP3 is available for 14 days under
**Artifacts → episode-mp3** on the workflow run, including if Pages deployment
fails. An incomplete render or a failed feed check stops deployment.
