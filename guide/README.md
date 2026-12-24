# Words of a guide track

"Analyze song" in LibreTracks listens to the guide track of a multitrack and
turns "Verse", "Chorus"... into markers. It uses the names of the markers in
each language's translation. To teach it other ways of saying them, and how
the count goes, add `<code>.json` here:

```json
{
  "counts": ["yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan"],
  "words": {
    "chorus": ["kertosäe", "kertsi"],
    "verse": ["säkeistö"]
  }
}
```

The names on the left are the ones in [RECORDINGS.md](../RECORDINGS.md),
without the number. In `counts`, `|` separates two ways of saying the same
number (`"un|une"`).

The app already knows the words of English, Spanish, Portuguese, French,
German, Italian, Dutch, Polish, Romanian, Ukrainian, Russian, Korean, Chinese,
Japanese and Indonesian; a file here adds to them.
