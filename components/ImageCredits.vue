<script setup lang="ts">
/**
 * <ImageCredits deck="day1" />  — MLA 9 image credits generated from
 * data/images.manifest.json. After scripts/fetch_images.py runs, each entry
 * includes the exact source page and license it resolved.
 */
import { computed } from 'vue'
import manifest from '../data/images.manifest.json'
const props = defineProps<{ deck?: string }>()
const items = computed(() => (manifest as any).images
  .filter((i: any) => !props.deck || (i.decks ?? []).includes(props.deck))
  .sort((a: any, b: any) => (a.creator ?? '').localeCompare(b.creator ?? '')))
function site(i: any) {
  const u = i.resolved?.source_url ?? ''
  if (u.includes('wikimedia')) return 'Wikimedia Commons'
  if (u.includes('shakespearedocumented')) return 'Shakespeare Documented'
  if (u.includes('folger')) return 'Folger Shakespeare Library'
  if (u.includes('archive.org')) return 'Internet Archive'
  if (u.includes('standardebooks')) return 'Standard Ebooks'
  return ''
}
const bare = (u?: string) => (u ?? '').replace(/^https?:\/\//, '')
</script>

<template>
  <ol class="credits">
    <li v-for="i in items" :key="i.id">
      {{ (i.creator ?? 'Unknown artist').replace(/\.$/, '') }}.
      <template v-if="i.title.startsWith('“')">{{ i.title }}</template><em v-else>{{ i.title }}</em>.
      {{ i.date }}, {{ i.institution }}.
      <template v-if="site(i)"><em>{{ site(i) }}</em>, {{ bare(i.resolved?.source_url) }}.</template>
      <template v-else-if="i.page_url">{{ bare(i.page_url) }}.</template>
    </li>
  </ol>
</template>

<style scoped>
.credits { list-style: none; padding: 0; margin: 0; columns: 2; column-gap: 2rem; font-family: var(--va-sans); font-size: .58rem; line-height: 1.35; }
.credits li { break-inside: avoid; padding-left: 1.6em; text-indent: -1.6em; margin-bottom: .35rem; overflow-wrap: anywhere; }
</style>
