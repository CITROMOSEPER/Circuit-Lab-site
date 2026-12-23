# Circuit Lab site

The landing page for [Circuit Lab](https://github.com/CITROMOSEPER/Circuit-Lab), the free circuit simulator that runs in your browser. The app itself lives at **https://citromoseper.github.io/Circuit-Lab/**; this repository is only the page that introduces it, published at **https://citromoseper.github.io/Circuit-Lab-site/**. It is kept separate, so an installed copy of the app always opens on the circuit, never on this page.

It looks and works like the [Whiteboard site](https://citromoseper.github.io/Whiteboard-site/): the same generator, styles, script and fonts. A plain static site: no trackers, nothing loaded from other servers. Every page exists in each of the app's 14 languages as real HTML, so search engines can read all of them.

- `content/`: the text, in 14 languages (`strings.json`, `strings-pages.json`) and the list of tutorials (`site.json`, with the ones the home page shows in `teasers`). Menu names in the tutorials match the app's own wording in each language. The general texts (navigation, support, footer) are the Whiteboard site's.
- `tools/build.py`: writes the pages from `content/`. Home, Features, Tutorials, Support and Privacy, English at the top level and the other languages under `hu/`, `de/`, and so on, plus `sitemap.xml`. Run `python tools/build.py` after changing any text, and commit the result.
- The privacy policy (`privacy/`) is written in English, which is the version that applies, and translated. Keep it true to what the app does: change it in `content/strings-pages.json` (`privLead`, `pv1t`…) whenever the app starts sending data anywhere new.
- `css/site.css`: styles, with a light and a dark colour set (the Whiteboard site's).
- `js/site.js`:
  - Language: a language picked in the header is remembered; on a first visit, the English page goes to the browser's language.
  - Theme: follows the system until the switch in the header is used.
  - Tutorials: tabs and steps; `tutorials/#tutNova` opens a topic directly.
- `img/hero-*.webp`, `img/shots/`: the home page's clip and the tutorials' clips, in light and dark versions.
- `fonts/`: Bricolage Grotesque, Inter and Caveat, self-hosted (SIL Open Font License, see `fonts/OFL.txt`).

## Remaking the clips

The home page's clip and the tutorials' steps are short recordings of the real app, made by a script (the Whiteboard site's): it opens the app in headless Chrome (or Edge), sets up each scene, then uses the app with a real mouse and keyboard while the browser's own screencast records it. A visible cursor shows each tap and drag. The result is animated WebP (it plays like a GIF, but is smaller and sharper), in light and dark versions.

```
pip install playwright pillow
python tools/clips.py                                        # every clip, from the published app
python tools/clips.py http://localhost:8765/ light hero sc-mode   # a local copy, some clips, light only
python tools/clips.py "../Circuit Lab app" ar-code bl-drag    # the app's folder, shown at its published address
```

With the app's folder, a version that isn't published yet is recorded with its real links and QR codes. A clip takes about 15 seconds to record (it plays in real time) and is written by other processes meanwhile (`ENCODERS`, 3 by default): run one recorder at a time, or the simulations in the clips slow down.

The clips are in `tools/clip_scenes.py` (the home page's is `hero`); they write `img/hero-*.webp` and `img/shots/<step>-*.webp`. Each clip replaces the still that `tools/shots.py` (below) would make under the same name, so use one or the other for a step. `SHEET=<folder>` also writes a strip of each clip's frames there, to look at a clip without playing it. `img/og.png`, the picture shown when the site is shared, is a frame of `img/hero-light.webp`.

## Remaking the screenshots

Stills, for any step that should not move, are taken from the real app the same way. A script opens it in headless Chrome (or Edge), sets up each scene with the app's own example circuits and windows, and draws the red circles and arrows. Run it again after the app changes:

```
pip install playwright pillow
python tools/shots.py                                   # every scene, from the published app
python tools/shots.py http://localhost:8765/ hero sc-mode   # a local copy of the app, only some scenes
```

The scenes are defined in `tools/shots.py`; the helpers are in `tools/shots.js`. `SHOTS_THEMES=dark` makes only the dark versions. Nova's scenes show its panel without asking it anything, so no AI key is needed and nothing is sent anywhere. Until a change is published, take the new scenes from a local copy of the app (the second example).

## Trying it locally

```
python -m http.server 5174
```

Then open http://localhost:5174/.

## Licence

MIT, see `LICENSE`. The fonts keep their own licence (`fonts/OFL.txt`).
