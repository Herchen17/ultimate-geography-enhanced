# Enhanced edition source

The public edition is built from `notes.jsonl` and `model.json`. Each row in the notes file contains one upstream English note GUID, eight Anki fields and its study tags. The build derives a stable Enhanced GUID from the source GUID and generates the four standard card templates when the corresponding fields are present.

`media-credits.csv` lists every image included in the APKG with the credit, source, licence where supplied, modifications and SHA-256. Original upstream sources and release tooling remain available in the repository. See the [upstream README](../UPSTREAM.md), [source list](../sources.csv) and [licence](../LICENSE.md).

## Coverage

- All 319 English v5.3 note GUIDs match. The legacy English name **East Timor** is retained with **Timor-Leste** as a clue. Artsakh is a separate historical note carried from the earlier personal deck.
- The Git branch starts at upstream commit [`46ce8fe`](https://github.com/anki-geo/ultimate-geography/commit/46ce8fe14ec84eb39763310179f25d6ff9ca4c73). The Enhanced package uses current upstream map and flag assets for shared records and retains the historical Artsakh map and flag with their original credits.
- The four places added to the upstream development branch after v5.3 are outside this beta. They are the Strait of Malacca, Strait of Hormuz, Strait of Gibraltar and Gulf of Oman.
- Two old inline images carried incomplete redistribution records. The **Tripoli arch photo** and **Denmark Strait diagram** were left out of the public edition. The notes, review prompts and separately credited story images remain.
- Population figures refer to the dates and geographic units shown where available. Capital names follow the deck’s stated conventions. Locator maps provide geographic orientation.

## Build the package

Use Python with Anki’s `anki` package installed. The initial build used Anki 25.09.2. The media archive ships inside the release APKG. To rebuild after a text or template change, point the builder at an already released APKG with the same images.

```sh
python enhanced/build.py Ultimate-Geography-Enhanced-next.apkg --media-from /path/to/released.apkg
```

For a media update, use `--media-dir` with the credited files matching the checksums in the asset register. Keep each note’s `source_guid`, the note type name and its field order stable across releases. Test import alongside an installed copy and re-import after a review before announcing an update. The package contains new cards and uses the recipient’s deck defaults.

When editing a story, keep the summary short, put the explanation inside its disclosure and attach a source to the claim it supports. Keep figure credits alongside the picture, and update the asset register when you change the file.

## Screenshot credits

The examples are rendered from the actual Anki cards. The earlier Paramaribo image shows the previous personal edition.

- Scotland’s flag and regional map come from [upstream’s asset list](../sources.csv). The Edinburgh locator uses [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/).
- The Aral Sea comparison uses imagery by Jesse Allen / NASA Earth Observatory from [The Aral Sea Loses Its Eastern Lobe](https://science.nasa.gov/earth/earth-observatory/the-aral-sea-loses-its-eastern-lobe-84437/). See [NASA’s media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).
- The Paramaribo photograph is [Srmosqueandsynagogue.jpg by Sanoesie101](https://commons.wikimedia.org/wiki/File:Srmosqueandsynagogue.jpg), used at card size under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Suriname’s map and flag come from [upstream’s asset list](../sources.csv).
