<script setup lang="ts">
/* layout: cover — reading panel left, full-bleed plate right. frontmatter: figure (manifest id), fit, pos */
defineProps<{ figure?: string; fit?: 'cover' | 'contain'; pos?: string }>()
</script>
<template>
  <div class="slidev-layout cover">
    <div class="va-cover-text"><slot /></div>
    <div class="va-cover-img"><Fig v-if="figure" :id="figure" h="100%" :fit="fit ?? 'cover'" :pos="pos ?? 'center'" nocap /></div>
  </div>
</template>
