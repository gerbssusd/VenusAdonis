<script setup lang="ts">
/**
 * <Movements :here="3" />  — the poem's seven movements on one bar, with a
 * tonal gradient from comic (left) to tragic (right). Widths are proportional
 * to line counts, so the bar is also a map of where the poem spends its time.
 */
import { computed } from 'vue'
const props = defineProps<{ here?: number; tone?: boolean }>()
const parts = [
  { a: 1, b: 258, name: 'First wooing', sub: 'dawn to noon' },
  { a: 259, b: 324, name: 'The horses', sub: 'courser & jennet' },
  { a: 325, b: 588, name: 'Second wooing', sub: 'the faint, the kiss' },
  { a: 589, b: 810, name: 'The boar foretold', sub: 'Wat; love vs. lust' },
  { a: 811, b: 852, name: 'Night', sub: 'Venus alone' },
  { a: 853, b: 1164, name: 'The hunt & lament', sub: 'Death, the boar, prophecy' },
  { a: 1165, b: 1194, name: 'Metamorphosis', sub: 'flower & flight' },
]
const total = 1194
const segs = computed(() => parts.map((p, i) => ({ ...p, i: i + 1, w: ((p.b - p.a + 1) / total) * 100 })))
</script>

<template>
  <div class="mv">
    <div class="mv__bar">
      <div v-for="s in segs" :key="s.i" class="mv__seg" :class="{ on: here === s.i, dim: here && here !== s.i }" :style="{ width: s.w + '%' }">
        <span class="mv__n">{{ s.i }}</span>
      </div>
    </div>
    <div class="mv__labels">
      <div v-for="s in segs" :key="s.i" class="mv__lab" :class="{ on: here === s.i }">
        <i>{{ s.i }}</i><b>{{ s.name }}</b><small>{{ s.a }}–{{ s.b }} · {{ s.sub }}</small>
      </div>
    </div>
    <div v-if="tone" class="mv__tone"><span>comic, Ovidian play</span><span>elegy, prophecy</span></div>
  </div>
</template>

<style scoped>
.mv { font-family: var(--va-sans); margin: .8rem 0; }
.mv__bar { display: flex; height: 2.1rem; border-radius: 3px; overflow: hidden; outline: 1px solid var(--va-tyrian); }
.mv__seg { position: relative; background: var(--va-paper); border-right: 1px solid var(--va-tyrian); transition: background .3s; }
.mv__seg:nth-child(odd) { background: var(--va-tyrian-wash); }
.mv__seg.on { background: var(--va-rose) !important; }
.mv__seg.on .mv__n { color: #fff; }
.mv__seg.dim { opacity: .55; }
.mv__n { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font-size: .7rem; font-weight: 700; color: var(--va-tyrian); white-space: nowrap; font-variant-numeric: tabular-nums; }
.mv__labels { display: grid; grid-template-columns: repeat(7, 1fr); gap: .5rem; margin-top: .6rem; }
.mv__lab { font-size: .62rem; line-height: 1.25; color: var(--va-muted); border-top: 2px solid var(--va-line); padding-top: .3rem; }
.mv__lab i { font-style: normal; font-weight: 700; color: var(--va-tyrian); margin-right: .25rem; }
.mv__lab b { color: var(--va-ink); font-weight: 600; font-size: .7rem; }
.mv__lab small { display: block; font-size: .6rem; }
.mv__lab.on { border-color: var(--va-rose); }
.mv__lab.on b { color: var(--va-rose); }
.mv__tone { margin-top: .6rem; height: 1.3rem; border-radius: 2px; display: flex; justify-content: space-between; align-items: center; padding: 0 .6rem;
  background: linear-gradient(90deg, #f6e7ea, var(--va-rose) 70%, var(--va-tyrian)); font-size: .62rem; color: var(--va-ink); }
.mv__tone span:last-child { color: #fff; }
</style>
