<script setup lang="ts">
/* layout: figure-right — argument beside a credited image. frontmatter: figure (manifest id), fit, cap, pos */
defineProps<{ figure: string; fit?: 'cover' | 'contain'; cap?: string; pos?: string }>()
</script>
<template>
  <div class="slidev-layout va-fig va-fig--right">
    <div class="va-fig__text"><slot /></div>
    <div class="va-fig__img"><Fig :id="figure" h="25.5rem" :fit="fit ?? 'contain'" :cap="cap" :pos="pos ?? 'center'" /></div>
  </div>
</template>
<style>
.va-fig { display: grid; gap: 2rem; align-items: center; }
.va-fig--right { grid-template-columns: 1.25fr 1fr; }
.va-fig--left { grid-template-columns: 1fr 1.25fr; }
.va-fig--left .va-fig__img { order: -1; }
</style>
