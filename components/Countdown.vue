<script setup lang="ts">
/** <Countdown :minutes="6" label="Pairs" /> — click to start/pause, double-click to reset. In-class decks only. */
import { ref, computed, onUnmounted } from 'vue'
const props = withDefaults(defineProps<{ minutes: number; label?: string }>(), { label: 'Work time' })
const left = ref(props.minutes * 60)
const running = ref(false)
let t: ReturnType<typeof setInterval> | undefined
function toggle() {
  if (running.value) { clearInterval(t); running.value = false; return }
  running.value = true
  t = setInterval(() => { if (left.value > 0) left.value--; else { clearInterval(t); running.value = false } }, 1000)
}
function reset() { clearInterval(t); running.value = false; left.value = props.minutes * 60 }
onUnmounted(() => clearInterval(t))
const mmss = computed(() => `${Math.floor(left.value / 60)}:${String(left.value % 60).padStart(2, '0')}`)
const pct = computed(() => 100 * left.value / (props.minutes * 60))
</script>

<template>
  <button class="cd" :class="{ running, done: left === 0 }" @click="toggle" @dblclick="reset" :aria-label="`${label} timer`">
    <Icon name="timer" size="1.1rem" />
    <span class="lab">{{ label }}</span>
    <span class="time">{{ mmss }}</span>
    <span class="bar" :style="{ width: pct + '%' }" />
  </button>
</template>

<style scoped>
.cd { position: relative; overflow: hidden; display: inline-flex; align-items: center; gap: .55rem; font-family: var(--va-sans); padding: .4rem .9rem; border: 1.5px solid var(--va-tyrian); border-radius: 4px; background: #fff; color: var(--va-tyrian); cursor: pointer; }
.cd:focus-visible { outline: 3px solid var(--va-rose); outline-offset: 2px; }
.lab { font-size: .72rem; }
.time { font-size: 1.15rem; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--va-ink); }
.bar { position: absolute; left: 0; bottom: 0; height: 3px; background: var(--va-rose); transition: width 1s linear; }
.cd.done { border-color: var(--va-rose); animation: pulse 1.2s ease-in-out 3; }
@keyframes pulse { 50% { background: var(--va-rose-wash); } }
@media (prefers-reduced-motion: reduce) { .cd.done { animation: none; } .bar { transition: none; } }
</style>
