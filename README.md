# Venus and Adonis — Slidev decks (Days 1, 3, 5)

Three lecture decks, each in two versions, generated from one source:

| File | Use |
|---|---|
| `dayN-inclass.md` | In-class: facilitation notes with minute timings, click-builds, live timers |
| `dayN-video.md` | deck2video: spoken narration in the notes, builds flattened, "pause the video" slides instead of live activities |
| `source/dayN.src.md` | **Edit these**, then run `npm run versions` |

## Quick start
```bash
npm install
npm run images          # downloads every image + writes MLA credits (needs internet)
npm run versions        # regenerates the six deck files and runs checks
npm run dev:day1        # preview
npm run build           # all six decks + landing page in dist/ (what Vercel runs)
npm run preview         # serve dist/ locally to check before pushing
```

## How the pieces fit
- **Text:** `data/poem.json` is the Folger edition (Mowat and Werstine), 1,194 lines, extracted from the Folger PDF; all 238 printed line numbers were checked against the sequential count. `<Stanza :from="229" :to="234" />` reads from it, so on-screen quotations and line numbers cannot drift.
- **Images:** `data/images.manifest.json` lists every image. `scripts/fetch_images.py` resolves each through a direct URL, a Folger page, an exact Wikimedia Commons file, or a license-filtered Commons search; resizes; and writes the source URL and license back. `<ImageCredits deck="day1">` builds the MLA credit slide from it. Until an image is downloaded, a titled placeholder plate renders. Options: `--dry-run`, `--only id …`, `--force`, `--placeholders`.
- **Per-deck credits** are synced automatically: `build_versions.py` records which deck uses which image.
- **Checks** (`npm run versions`): every slide has notes for its version; narration has no markdown or abbreviations a TTS voice would misread; every Stanza range is valid; every figure exists in the manifest.
- **Icons:** `components/Icon.vue` inlines Lucide SVG paths (no iconify package; safe on Vercel).
- **Fonts:** bundled via @fontsource (IM Fell English, Alegreya Sans); no Google Fonts call.
- **Visual QA:** `python3 scripts/qa_screens.py dist/day1-video /tmp/shots` screenshots every slide with Playwright (build without `--base` for local QA).

## Components
`Stanza` · `ColorTrack` (red/white/purple imagery across all 1,194 lines, hover for the line) · `Movements` (the poem's seven movements, proportional) · `SenseLadder` (Asals's hierarchy of the senses) · `CriticCard` · `Countdown` (in-class only) · `Fig` · `ImageCredits` · layouts `cover`, `figure-left`, `figure-right`.

## deck2video notes
Video decks contain no click-builds (one frame per slide). In-class-only activity slides are replaced by fenced video-only "pause" slides; see `<!-- @begin video -->` in the sources.

## Deploying to Vercel (GitHub → Vercel)
1. **Locally, before the first push:** `npm install`, `npm run images` (check that `public/images/` filled), `npm run versions`, `npm run build`, `npm run preview`.
2. **Commit everything except what `.gitignore` excludes.** In particular, commit `public/images/` (Vercel cannot download them for you), the six `dayN-*.md` files, and `package-lock.json`.
3. **In Vercel:** Add New → Project → import the repo. `vercel.json` sets everything, so leave Framework Preset as **Other** and do not override the build settings. Node 20 or newer (set in `package.json`).
4. **Result:** `https://<project>.vercel.app/` is a landing page; each deck lives at `/day1-inclass/`, `/day1-video/`, and so on. Deep links (`/day3-inclass/6`) and presenter view (`/day3-inclass/presenter/1`) work through the rewrites in `vercel.json`.
5. **Updating:** edit `source/`, run `npm run versions`, commit, push. Vercel rebuilds automatically (about a minute).

**Canvas links:** paste `https://<project>.vercel.app/day1-inclass/1` (etc.) onto the Day 1, 3, and 5 pages, or into `canvas-source/links.json`. The `video` link in Canvas should point to the rendered video, not the video-edition deck.

**Privacy note:** the site is public. Anyone with the URL can open presenter view and read the facilitation notes (these contain no exam content). To restrict it, turn on Vercel Deployment Protection, or keep the repo and site URL unlisted.
# VenusAdonis
# VenusAdonis
