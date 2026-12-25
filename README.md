# LibreTracks languages

Languages that [LibreTracks](https://github.com/otonielpv/LibreTracks) can
download: the texts of the app and the recordings of its voice guide. English,
Spanish and Portuguese come inside the app; the rest are downloaded from
**Settings › General › More languages** and then work offline.

## Translate the app

On the web, with no files to touch:
[LibreTracks on Weblate](https://hosted.weblate.org/engage/libretracks/). A
language appears in the app when it is 80 % translated, and what is missing
shows in English. New translations are picked up here every few hours, without
waiting for a new version of the app.

## Record a voice

1. Record the 76 files listed in [RECORDINGS.md](RECORDINGS.md), in three
   folders: `sections`, `cues` and `counts`.
2. Check them: `python scripts/pack_voice.py uk path/to/folder`.
3. [Open an issue](https://github.com/otonielpv/libretracks-languages/issues/new)
   with a link to the zip it creates.

The voice must be yours, or you must have the permission of the person who
speaks, also if you clone it with a tool. Say in the issue that it can be
distributed with LibreTracks, and how you want to be credited.

### Voices

| Language | Voice |
|---|---|
| Ukrainian (`uk`) | [mstoiakevych](https://github.com/mstoiakevych) |

## Teach "Analyze song" your language

See [guide/README.md](guide/README.md).

## How it works

| File | What it is |
|---|---|
| `manifest.json` | What the app reads: the languages, with the address and SHA-256 of each file. Generated. |
| `texts/<code>/<revision>.json` | The texts of a language. Generated. |
| `voices.json` | The published voices. Written by `scripts/pack_voice.py --publish`. |
| `guide/<code>.json` | Extra words for "Analyze song". |

The [Build](.github/workflows/build.yml) workflow reads the `dev` branch of
LibreTracks, where Weblate sends the translations, and commits what changed.
It runs every six hours, on each push and by hand. GitHub turns off scheduled
workflows after 60 days without commits; if that happens, enable it again in
the Actions tab.

To try it locally: `python scripts/build_texts.py path/to/LibreTracks`.

Texts are under the license of LibreTracks (AGPL-3.0).
