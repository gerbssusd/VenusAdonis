<script setup lang="ts">
/**
 * <SenseLadder :marks="[{ sense: 'touch', at: '143', label: 'early' }]" />
 * The Neoplatonic hierarchy of the senses (Ficino, Castiglione, Pico) as Asals
 * uses it: sight and hearing perceive beauty and belong to love; smell, taste,
 * and touch are "blind" and belong to appetite. Marks place Venus on the ladder.
 */
const props = withDefaults(defineProps<{ marks?: { sense: string; at: string; label: string }[] }>(), { marks: () => [] })
const rungs = [
  { key: 'sight', icon: 'eye', name: 'Sight', gloss: 'beauty of body; the eye “levels at” beauty' },
  { key: 'hearing', icon: 'ear', name: 'Hearing', gloss: 'beauty of sound and voice' },
  { key: 'smell', icon: 'flower-2', name: 'Smell', gloss: '“blind” sense' },
  { key: 'taste', icon: 'utensils', name: 'Taste', gloss: '“blind” sense' },
  { key: 'touch', icon: 'hand', name: 'Touch', gloss: 'lowest; for Ficino, “not a part of love”' },
]
const at = (k: string) => props.marks.filter(m => m.sense === k)
</script>

<template>
  <div class="ladder">
    <div class="bracket love">love: desire for beauty</div>
    <div class="bracket lust">appetite / lust</div>
    <div v-for="(r, i) in rungs" :key="r.key" class="rung" :class="{ high: i < 2 }">
      <Icon :name="r.icon" size="1.25rem" />
      <div class="nm"><b>{{ r.name }}</b><small>{{ r.gloss }}</small></div>
      <div class="marks">
        <span v-for="m in at(r.key)" :key="m.label + m.at" class="mk">{{ m.label }} <em>l. {{ m.at }}</em></span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ladder { position: relative; font-family: var(--va-sans); padding-left: 7.2rem; }
.rung { display: grid; grid-template-columns: 1.8rem 15rem 1fr; align-items: center; gap: .6rem; padding: .42rem .6rem; border-bottom: 1px solid var(--va-line); color: var(--va-muted); }
.rung.high { color: var(--va-tyrian); }
.nm b { display: block; font-size: .95rem; color: var(--va-ink); }
.nm small { font-size: .64rem; }
.marks { display: flex; flex-wrap: wrap; gap: .3rem; }
.mk { background: var(--va-rose); color: #fff; font-size: .66rem; padding: .12rem .5rem; border-radius: 999px; }
.mk em { opacity: .85; font-style: normal; }
.bracket { position: absolute; left: 0; width: 6.4rem; font-size: .66rem; line-height: 1.2; padding: .3rem .5rem; border-right: 3px solid; }
.bracket.love { top: 0; height: 40%; border-color: var(--va-tyrian); color: var(--va-tyrian); }
.bracket.lust { top: 41%; height: 59%; border-color: var(--va-rose); color: var(--va-rose); }
</style>
