<script setup lang="ts">
/**
 * <Fig id="titian" h="22rem" />  — an image from data/images.manifest.json with
 * a short credit line. If the file has not been downloaded yet, a titled plate
 * renders instead, so the deck never shows a broken image.
 */
import { computed, ref } from 'vue'
import manifest from '../data/images.manifest.json'
const props = withDefaults(defineProps<{ id: string; h?: string; fit?: 'cover' | 'contain'; cap?: string; nocap?: boolean; pos?: string }>(), { h: '20rem', fit: 'contain', pos: 'center' })
const item = computed(() => (manifest as any).images.find((i: any) => i.id === props.id) ?? { title: props.id, file: '' })
const broken = ref(false)
const src = computed(() => `${import.meta.env.BASE_URL}images/${item.value.file}`)
const credit = computed(() => props.cap ?? [item.value.creator, item.value.title, item.value.date].filter(Boolean).join(', ') + (item.value.institution ? `. ${item.value.institution}` : ''))
</script>

<template>
  <figure class="fig">
    <div class="frame" :style="{ height: h }">
      <img v-if="!broken" :src="src" :alt="item.title" :style="{ objectFit: fit, objectPosition: pos }" @error="broken = true" />
      <div v-else class="plate"><Icon name="flower" size="2rem" /><b>{{ item.title }}</b><small>{{ item.creator }} · {{ item.date }}</small></div>
    </div>
    <figcaption v-if="!nocap">{{ credit }}.</figcaption>
  </figure>
</template>

<style scoped>
.fig { margin: 0; }
.frame { width: 100%; display: flex; align-items: center; justify-content: center; overflow: hidden; }
img { width: 100%; height: 100%; }
.plate { width: 100%; height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: .3rem; text-align: center; padding: 1rem;
  color: #fff; font-family: var(--va-sans);
  background: repeating-conic-gradient(var(--va-tyrian) 0 25%, #6b2f67 0 50%) 0 0 / 3rem 3rem; }
.plate b { font-family: var(--va-serif); font-size: 1.05rem; font-weight: 400; }
.plate small { font-size: .7rem; opacity: .85; }
figcaption { font-family: var(--va-sans); font-size: .6rem; color: var(--va-muted); margin-top: .3rem; line-height: 1.3; }
</style>
