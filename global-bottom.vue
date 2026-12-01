<script setup lang="ts">
/* The signature: a strip of Shakespeare's new flower, "purple ... chequer'd with white" (l. 1168), down every slide's edge. */
import { computed } from 'vue'
import { useNav } from '@slidev/client'
const { currentPage, currentLayout, total } = useNav()
const bare = computed(() => ['cover', 'end', 'intro'].includes(currentLayout.value))
</script>

<template>
  <div class="va-chequer" :class="{ wide: bare }" aria-hidden="true" />
  <footer v-if="!bare" class="va-foot">
    <span>Venus and Adonis · {{ $slidev.configs.title }}</span>
    <span class="pg">{{ currentPage }} / {{ total }}</span>
  </footer>
</template>

<style>
.va-chequer { position: absolute; left: 0; top: 0; bottom: 0; width: 10px; z-index: 5;
  background: repeating-conic-gradient(var(--va-tyrian) 0 25%, #fff 0 50%) 0 0 / 10px 10px; }
.va-chequer.wide { width: 22px; background-size: 22px 22px; }
.va-foot { position: absolute; left: 34px; right: 28px; bottom: 10px; display: flex; justify-content: space-between; font-family: var(--va-sans); font-size: 10px; color: var(--va-muted); z-index: 5; }
.va-foot .pg { font-variant-numeric: tabular-nums; }
</style>
