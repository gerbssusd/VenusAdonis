#!/usr/bin/env node
/**
 * build-site.mjs — builds all six decks into one static site for Vercel.
 *
 *   dist/index.html            landing page linking every deck
 *   dist/day1-inclass/ …       each deck built with its own base path
 *
 * Runs on Vercel (npm run build) and locally (macOS, Windows, Linux). It does not
 * regenerate the decks or fetch images: commit the output of `npm run versions`
 * and the files in public/images before you push.
 */
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const DAYS = [
  { id: 'day1', label: 'Day 1', topic: 'Myth, form, and revision' },
  { id: 'day3', label: 'Day 3', topic: 'The first readers' },
  { id: 'day5', label: 'Day 5', topic: 'The education of a goddess' },
]
const VERSIONS = ['inclass', 'video']
const bin = join('node_modules', '.bin', process.platform === 'win32' ? 'slidev.cmd' : 'slidev')

// Warn (do not fail) if images were never downloaded: decks still render placeholder plates.
const imgs = existsSync('public/images') ? readdirSync('public/images').filter(f => /\.(jpe?g|png)$/i.test(f)) : []
const manifest = JSON.parse(readFileSync('data/images.manifest.json', 'utf8'))
const missing = manifest.images.filter(i => i.decks?.length && !imgs.includes(i.file)).map(i => i.file)
if (missing.length) console.warn(`\n⚠  ${missing.length} image(s) not in public/images (placeholders will show):\n   ${missing.join('\n   ')}\n`)

rmSync('dist', { recursive: true, force: true })
mkdirSync('dist')
for (const { id } of DAYS) {
  for (const v of VERSIONS) {
    const deck = `${id}-${v}`
    if (!existsSync(`${deck}.md`)) throw new Error(`${deck}.md is missing: run "npm run versions" locally and commit the result.`)
    console.log(`\n▸ building ${deck}`)
    execFileSync(bin, ['build', `${deck}.md`, '--out', `dist/${deck}`, '--base', `/${deck}/`], { stdio: 'inherit', shell: process.platform === 'win32' })
  }
}

const card = ({ id, label, topic }) => `
  <article>
    <h2><span>${label}</span>${topic}</h2>
    <ul>
      <li><a href="/${id}-inclass/1">In-class slides</a><small>press <kbd>f</kbd> for fullscreen, <kbd>o</kbd> for overview</small></li>
      <li><a href="/${id}-inclass/presenter/1">Presenter view</a><small>facilitation notes and timer (instructor)</small></li>
      <li><a href="/${id}-video/1">Video edition</a><small>for deck2video recording</small></li>
    </ul>
  </article>`

writeFileSync('dist/index.html', `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Venus and Adonis · Slides</title>
<style>
  :root { --ink:#231b2b; --rose:#a3172f; --tyrian:#5a2357; --muted:#6e6474; --line:#e4dde6; }
  * { box-sizing: border-box; }
  body { margin:0; font: 17px/1.5 'Gill Sans','Segoe UI',system-ui,sans-serif; color:var(--ink); background:#fcfbfc;
         border-left: 14px solid; border-image: repeating-linear-gradient(var(--tyrian) 0 14px,#fff 14px 28px) 14; min-height:100vh; }
  main { max-width: 860px; margin: 0 auto; padding: 3.5rem 1.5rem; }
  h1 { font: 400 2.6rem/1.1 Georgia,'Iowan Old Style',serif; margin: 0 0 .4rem; }
  .sub { color: var(--muted); margin: 0 0 2.5rem; }
  article { border-top: 2px solid var(--tyrian); padding: 1rem 0 1.4rem; }
  h2 { font: 400 1.5rem Georgia,serif; margin: 0 0 .6rem; }
  h2 span { display:inline-block; min-width: 4.2rem; color: var(--rose); font: 700 .8rem/1 'Gill Sans',system-ui,sans-serif; text-transform:none; }
  ul { list-style:none; margin:0; padding:0; display:grid; grid-template-columns: repeat(auto-fit,minmax(220px,1fr)); gap:.6rem 1.4rem; }
  a { color: var(--tyrian); font-weight: 600; text-decoration: none; border-bottom: 1px solid var(--line); }
  a:hover, a:focus-visible { color: var(--rose); border-color: var(--rose); outline: none; }
  small { display:block; color: var(--muted); font-size: .8rem; }
  kbd { font: .75rem ui-monospace,monospace; border:1px solid var(--line); border-radius:3px; padding:0 .25rem; }
  footer { margin-top: 2.5rem; color: var(--muted); font-size: .8rem; }
</style></head>
<body><main>
  <h1>Venus and Adonis</h1>
  <p class="sub">Introduction to Shakespeare · lecture slides for the two-week unit. Text: Folger edition (Mowat and Werstine).</p>
  ${DAYS.map(card).join('')}
  <footer>Images are credited on each deck’s final slide. Built ${new Date().toISOString().slice(0, 10)}.</footer>
</main></body></html>
`)
console.log('\n✓ site built in dist/  (open dist/index.html via a local server, e.g. npx serve dist)')
