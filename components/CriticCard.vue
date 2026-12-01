<script setup lang="ts">
/** <CriticCard name="C. S. Lewis" year="1954" stance="lust">paraphrase…</CriticCard> */
withDefaults(defineProps<{ name: string; year?: string; work?: string; stance?: 'lust' | 'love' | 'reader' | 'neutral' }>(), { stance: 'neutral' })
</script>

<template>
  <article class="critic" :class="`critic--${stance}`">
    <header><b>{{ name }}</b><span v-if="year">{{ year }}</span></header>
    <div v-if="work" class="work">{{ work }}</div>
    <div class="body"><slot /></div>
  </article>
</template>

<style scoped>
.critic { font-family: var(--va-sans); border-left: 4px solid var(--va-line); padding: .45rem .8rem; background: #fff; }
.critic--lust { border-color: var(--va-rose); }
.critic--love { border-color: var(--va-tyrian); }
.critic--reader { border-color: #4f6b45; }
header { display: flex; justify-content: space-between; align-items: baseline; gap: .6rem; }
header b { font-size: .92rem; color: var(--va-ink); }
header span { font-size: .7rem; color: var(--va-muted); font-variant-numeric: tabular-nums; }
.work { font-size: .66rem; font-style: italic; color: var(--va-muted); }
.body { font-size: .78rem; line-height: 1.45; margin-top: .25rem; color: var(--va-ink); }
.body :deep(p) { margin: .2rem 0; }
</style>
