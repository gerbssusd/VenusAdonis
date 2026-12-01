<script setup lang="ts">
/**
 * <Stanza :from="229" :to="234" hl="231" mark="park,deer" />
 * Pulls lines straight from data/poem.json (1,194 lines, numbered as in the
 * Folger and Arden editions), so the line numbers on screen can never drift
 * from the text. Rhyme letters follow the sixain pattern ababcc.
 */
import { computed } from 'vue'
import poem from '../data/poem.json'

const props = withDefaults(defineProps<{
  from: number
  to?: number
  hl?: string        // "231" or "229-230,233"
  mark?: string      // comma-separated words to emphasize
  speaker?: string
  rhyme?: boolean
  size?: 'sm' | 'md' | 'lg'
}>(), { rhyme: true, size: 'md' })

const end = computed(() => props.to ?? props.from + 5)
const lit = computed(() => {
  const s = new Set<number>()
  ;(props.hl ?? '').split(',').filter(Boolean).forEach(part => {
    const [a, b] = part.split('-').map(n => parseInt(n, 10))
    for (let n = a; n <= (b || a); n++) s.add(n)
  })
  return s
})
const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;')
const words = computed(() => (props.mark ?? '').split(',').map(w => w.trim()).filter(Boolean))
function render(t: string) {
  let out = esc(t)
  for (const w of words.value)
    out = out.replace(new RegExp(`\\b(${w}[a-z’']*)`, 'gi'), '<mark>$1</mark>')
  return out
}
const rows = computed(() => {
  const r = []
  for (let n = props.from; n <= end.value; n++)
    r.push({ n, text: render((poem as string[])[n - 1] ?? ''), letter: 'ababcc'[(n - 1) % 6], couplet: (n - 1) % 6 >= 4 })
  return r
})
const label = computed(() => props.from === end.value ? `line ${props.from}` : `lines ${props.from}–${end.value}`)
</script>

<template>
  <figure class="stanza" :class="`stanza--${size}`">
    <figcaption v-if="speaker" class="stanza__speaker">{{ speaker }}</figcaption>
    <ol class="stanza__lines">
      <li v-for="r in rows" :key="r.n" :class="{ lit: lit.has(r.n), couplet: r.couplet }">
        <span class="num" :class="{ major: r.n % 5 === 0 }">{{ r.n }}</span>
        <span class="txt" v-html="r.text" />
        <span v-if="rhyme" class="rhyme">{{ r.letter }}</span>
      </li>
    </ol>
    <div class="stanza__cite">Venus and Adonis, {{ label }}</div>
  </figure>
</template>

<style scoped>
.stanza { margin: 0.4rem 0; font-family: var(--va-serif); color: var(--va-ink); }
.stanza__speaker { font-family: var(--va-sans); font-size: .8rem; color: var(--va-tyrian); margin-bottom: .25rem; }
.stanza__lines { list-style: none; margin: 0; padding: 0; }
.stanza__lines li { display: grid; grid-template-columns: 2.6rem 1fr 1.2rem; align-items: baseline; padding: .05rem 0; }
.stanza__lines li.couplet .txt { padding-left: 1.4rem; }
.num { font-family: var(--va-sans); font-size: .62em; color: var(--va-tyrian); opacity: .5; text-align: right; padding-right: .8rem; font-variant-numeric: tabular-nums; }
.num.major { opacity: .9; }
.txt { line-height: 1.38; }
.rhyme { font-family: var(--va-sans); font-size: .6em; color: var(--va-rose); opacity: .7; text-align: right; font-style: italic; }
li.lit .txt { background: linear-gradient(transparent 62%, var(--va-rose-wash) 62%); }
li.lit .num { opacity: 1; color: var(--va-rose); font-weight: 700; }
.txt :deep(mark) { background: none; color: var(--va-rose); font-weight: 700; }
.stanza--sm { font-size: 1.02rem; } .stanza--md { font-size: 1.28rem; } .stanza--lg { font-size: 1.55rem; }
.stanza__cite { font-family: var(--va-sans); font-size: .72rem; color: var(--va-muted); margin: .35rem 0 0 2.6rem; font-style: italic; }
</style>
