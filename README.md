# [Show name]

[One or two sentences about what the show is.]

Feed: https://alfduck77.github.io/[repository-name]/feed.xml

## Before making an episode

Read RULES.md in [podcast-toolkit](https://github.com/alfduck77/podcast-toolkit). Those rules apply to every episode of every show. This page covers only what is particular to this one.

## Topics

[What the show covers, what it leaves out, and which topics matter most.]

## Sources

[Where stories come from, and any sources to use first or avoid.]

## Format

[The order of the episode, about how many stories, and how long the whole thing should run. The voice reads roughly 165 words a minute, so 20 minutes is about 3,300 words.]

## Schedule

[On request, or the days and time.]

## Making an episode

1. Research and write the script.
2. Save it on main as `episodes/YYYY-MM-DD.json`, in the format of [example-script.json](example-script.json). If that date already has an episode, use `YYYY-MM-DD-v2`. Never change the name of a published episode or write over it.
3. Saving the script starts the recording. Watch the **Publish** run under Actions. When it succeeds, the episode is in the feed. If it fails, read its log and say plainly what went wrong.

Do not change pronunciations, settings or the publishing file while making an episode.

## Files

| File | What it is for |
| --- | --- |
| `show.json` | The voice, usual length, and the feed's name, description and address |
| `episodes/` | Every script |
| `example-script.json` | The script format |
| `cover.jpg` | Cover art, if there is any: a square JPG at least 1,400 pixels wide |
| `.github/workflows/publish.yml` | Hands the recording and publishing to podcast-toolkit |
