<script setup lang="ts">
/**
 * <ColorTrack />  — Duncan-Jones's "much ado with red and white," counted.
 * Scans all 1,194 lines of data/poem.json for the poem's colour vocabulary and
 * plots each hit at its line number: red family above the rule, white family
 * below, purple as a full-height stroke. Hover a mark to read the line.
 */
import { computed } from 'vue'
import poem from '../data/poem.json'

const props = withDefaults(defineProps<{ from?: number; to?: number; showWords?: boolean }>(), { from: 1, to: 1194, showWords: true })
const RED = /\b(red|crimson|blush\w*|rose[ -]?cheek\w*|roses?|coral|cherr\w*|ruby|fire|fiery|scarlet|sanguine|blood\w*)\b/i
const WHITE = /\b(white\w*|pale\w*|lil(y|ies)|snow\w*|ivory|alabaster|silver|ashy)\b/i
const PURPLE = /\bpurple\b/i
const W = 1000, H = 150, mid = 80
const x = (n: number) => ((n - props.from) / (props.to - props.from)) * (W - 20) + 10
const hits = computed(() => (poem as string[]).flatMap((t, i) => {
  const n = i + 1
  if (n < props.from || n > props.to) return []
  const out: { n: number; t: string; k: string }[] = []
  if (PURPLE.test(t)) out.push({ n, t, k: 'purple' })
  if (RED.test(t)) out.push({ n, t, k: 'red' })
  if (WHITE.test(t)) out.push({ n, t, k: 'white' })
  return out
}))
const count = (k: string) => hits.value.filter(h => h.k === k).length
const ticks = computed(() => { const t = []; for (let n = 100; n <= props.to; n += 100) if (n >= props.from) t.push(n); return t })
</script>

<template>
  <figure class="ct">
    <svg :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="Distribution of red and white imagery across the poem">
      <line :x1="10" :x2="W - 10" :y1="mid" :y2="mid" class="rule" />
      <g v-for="n in ticks" :key="n">
        <line :x1="x(n)" :x2="x(n)" :y1="mid - 4" :y2="mid + 4" class="tick" />
        <text :x="x(n)" :y="H - 4" class="lab">{{ n }}</text>
      </g>
      <g v-for="(h, i) in hits" :key="i">
        <line v-if="h.k === 'red'" :x1="x(h.n)" :x2="x(h.n)" :y1="mid - 6" :y2="mid - 44" class="red"><title>{{ h.n }}: {{ h.t }}</title></line>
        <line v-else-if="h.k === 'white'" :x1="x(h.n)" :x2="x(h.n)" :y1="mid + 6" :y2="mid + 44" class="white"><title>{{ h.n }}: {{ h.t }}</title></line>
        <g v-else>
          <line :x1="x(h.n)" :x2="x(h.n)" :y1="12" :y2="H - 22" class="purple"><title>{{ h.n }}: {{ h.t }}</title></line>
          <text :x="x(h.n)" y="9" class="plab">purple · {{ h.n }}</text>
        </g>
      </g>
    </svg>
    <figcaption v-if="showWords">
      <span class="k red">red family <b>{{ count('red') }}</b> lines</span>
      <span class="k white">white family <b>{{ count('white') }}</b> lines</span>
      <span class="k purple">purple <b>{{ count('purple') }}</b></span>
      <span class="note">Counted from the full text, lines {{ from }}–{{ to }}. Red: red, crimson, blush, rose, coral, cherry, fire, blood. White: white, pale, lily, snow, ivory, alabaster, silver, ashy.</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.ct { margin: .4rem 0; }
svg { width: 100%; height: auto; overflow: visible; }
.rule { stroke: var(--va-ink); stroke-width: 1; }
.tick { stroke: var(--va-ink); stroke-width: 1; }
.lab { font: 11px var(--va-sans); fill: var(--va-muted); text-anchor: middle; }
.red { stroke: var(--va-rose); stroke-width: 2.4; }
.white { stroke: #b9aebd; stroke-width: 2.4; }
.purple { stroke: var(--va-tyrian); stroke-width: 3; stroke-dasharray: 4 3; }
.plab { font: 600 10px var(--va-sans); fill: var(--va-tyrian); text-anchor: end; }
figcaption { display: flex; flex-wrap: wrap; gap: .3rem 1.1rem; font: .7rem var(--va-sans); color: var(--va-muted); }
.k b { color: var(--va-ink); }
.k::before { content: ''; display: inline-block; width: .7rem; height: .7rem; margin-right: .35rem; vertical-align: -1px; }
.k.red::before { background: var(--va-rose); } .k.white::before { background: #b9aebd; } .k.purple::before { background: var(--va-tyrian); }
.note { flex-basis: 100%; font-size: .6rem; }
</style>
