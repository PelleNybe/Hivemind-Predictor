<template>
  <div
    class="temporal-timeline-container"
    :class="{ 'is-active': isDragging || isHovering }"
  >
    <div class="timeline-header">
      <span class="timeline-title">TEMPORAL SCRUBBER</span>
      <span class="timeline-meta" v-if="maxRounds > 0">
        ROUND <span class="mono">{{ currentRound }}</span> /
        <span class="mono">{{ maxRounds }}</span>
      </span>
    </div>

    <div
      class="timeline-track-area"
      role="slider"
      tabindex="0"
      :aria-valuenow="currentRound"
      :aria-valuemin="0"
      :aria-valuemax="maxRounds"
      aria-label="Temporal Timeline Scrubber"
      @keydown.left.prevent="handleKeyboardSeek(-1)"
      @keydown.right.prevent="handleKeyboardSeek(1)"
      @mouseenter="isHovering = true"
      @mouseleave="isHovering = false"
      @mousedown="startScrub"
      ref="trackArea"
    >
      <div class="timeline-track">
        <!-- Density graph (sparkline) -->
        <div
          class="density-bars"
          v-if="eventDensity && eventDensity.length > 0"
        >
          <div
            v-for="(val, idx) in eventDensity"
            :key="idx"
            class="density-bar"
            :style="{ height: val + '%' }"
            :class="{ 'is-past': idx / eventDensity.length <= progress }"
          ></div>
        </div>
        <div class="timeline-empty" v-else>
          <span>Awaiting Temporal Data</span>
        </div>

        <!-- Progress fill -->
        <div
          class="timeline-progress"
          :style="{ width: progress * 100 + '%' }"
        ></div>

        <!-- Playhead -->
        <div
          class="timeline-playhead"
          :style="{ left: progress * 100 + '%' }"
          :class="{ 'is-dragging': isDragging }"
        >
          <div class="playhead-line"></div>
          <div class="playhead-handle">
            <svg viewBox="0 0 24 24" fill="currentColor" width="10" height="10">
              <polygon points="12,2 22,12 12,22 2,12"></polygon>
            </svg>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue';

const props = defineProps({
  currentRound: { type: Number, default: 0 },
  maxRounds: { type: Number, default: 1 },
  eventDensity: { type: Array, default: () => [] }, // Array of numbers 0-100
});

const emit = defineEmits(['scrub', 'seek']);

const handleKeyboardSeek = (direction) => {
  if (props.maxRounds <= 0) return;
  const target = Math.max(
    0,
    Math.min(props.maxRounds, props.currentRound + direction)
  );
  emit('seek', target);
};

const trackArea = ref(null);
const isHovering = ref(false);
const isDragging = ref(false);
const localProgress = ref(0);

// ⚡ Optimization: Removed redundant watch, shallowRef (cachedDensityData), and computed (densityData).
// Vue props are already deeply reactive (or shallow reactive depending on how they are passed).
// Re-wrapping them in another ref via a watcher adds unnecessary tracking overhead,
// GC pressure, and calculation cycles every time the simulation updates the density array.
// Directly using props.eventDensity in the template is much faster.

const progress = computed(() => {
  if (isDragging.value) return localProgress.value;
  if (props.maxRounds <= 0) return 0;
  return Math.min(1, Math.max(0, props.currentRound / props.maxRounds));
});

// Cache trackArea bounding rect during scrubbing to avoid layout thrashing
let cachedRect = null;
let requestRef = null;

const updateProgressFromMouse = (e) => {
  if (!trackArea.value) return;

  // Use cached rect if dragging to avoid layout thrashing on mousemove
  const rect =
    isDragging.value && cachedRect
      ? cachedRect
      : trackArea.value.getBoundingClientRect();

  const x = Math.max(0, Math.min(e.clientX - rect.left, rect.width));
  const newProgress = x / rect.width;
  localProgress.value = newProgress;

  const targetRound = Math.max(
    0,
    Math.min(props.maxRounds, Math.round(newProgress * props.maxRounds))
  );
  emit('scrub', targetRound);
};

const startScrub = (e) => {
  isDragging.value = true;
  if (trackArea.value) {
    cachedRect = trackArea.value.getBoundingClientRect();
  }
  updateProgressFromMouse(e);
  window.addEventListener('mousemove', scrub);
  window.addEventListener('mouseup', endScrub);
};

const scrub = (e) => {
  if (isDragging.value) {
    if (requestRef) cancelAnimationFrame(requestRef);
    requestRef = requestAnimationFrame(() => {
      updateProgressFromMouse(e);
    });
  }
};

const endScrub = () => {
  if (isDragging.value) {
    isDragging.value = false;
    const targetRound = Math.max(
      0,
      Math.min(
        props.maxRounds,
        Math.round(localProgress.value * props.maxRounds)
      )
    );
    emit('seek', targetRound);
    window.removeEventListener('mousemove', scrub);
    window.removeEventListener('mouseup', endScrub);
    if (requestRef) cancelAnimationFrame(requestRef);
  }
};

onUnmounted(() => {
  window.removeEventListener('mousemove', scrub);
  window.removeEventListener('mouseup', endScrub);
  if (requestRef) cancelAnimationFrame(requestRef);
});
</script>

<style scoped>
/* Feature 4: Interactive Temporal Simulation Timeline */
.temporal-timeline-container {
  width: 100%;
  padding: 12px 20px;
  background-color: var(--bg-secondary);
  border-top: 1px solid var(--border-highlight);
  font-family: 'Space Grotesk', system-ui, sans-serif;
  user-select: none;
  transition: background-color 0.3s ease;
}

.temporal-timeline-container.is-active {
  background-color: #050505;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.timeline-title {
  font-size: 10px;
  font-weight: 700;
  color: var(--text-secondary);
  letter-spacing: 1.5px;
}

.timeline-meta {
  font-size: 11px;
  color: var(--text-muted);
  font-family: 'JetBrains Mono', monospace;
}

.timeline-meta .mono {
  color: var(--text-primary);
  font-weight: 600;
}

.timeline-track-area {
  height: 40px;
  position: relative;
  cursor: ew-resize;
  display: flex;
  align-items: flex-end;
  padding-bottom: 10px;
}

.timeline-track {
  width: 100%;
  height: 2px;
  background-color: var(--bg-tertiary);
  position: relative;
  border-radius: 1px;
}

.density-bars {
  position: absolute;
  bottom: 2px;
  left: 0;
  right: 0;
  height: 24px;
  display: flex;
  align-items: flex-end;
  gap: 2px;
  opacity: 0.4;
  pointer-events: none;
  transition: opacity 0.3s;
}

.temporal-timeline-container.is-active .density-bars {
  opacity: 0.8;
}

.density-bar {
  flex: 1;
  background-color: var(--text-primary);
  min-height: 2px;
  border-radius: 1px 1px 0 0;
  transition: background-color 0.2s;
}

.density-bar.is-past {
  background-color: var(--text-muted);
}

.timeline-progress {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background-color: var(--bg-primary);
  box-shadow: 0 0 8px rgba(255, 255, 255, 0.4);
}

.timeline-playhead {
  position: absolute;
  top: 0;
  width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  transform: translateX(-50%);
  pointer-events: none;
}

.playhead-line {
  width: 1px;
  height: 30px;
  background-color: var(--bg-primary);
  transform: translateY(-28px);
}

.playhead-handle {
  position: absolute;
  bottom: -4px;
  color: var(--text-primary);
  transition: transform 0.1s cubic-bezier(0.1, 0.8, 0.1, 1);
  filter: drop-shadow(0 0 4px rgba(255, 255, 255, 0.5));
}

.timeline-playhead.is-dragging .playhead-handle {
  transform: scale(1.5);
  filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.8));
}

.temporal-timeline-container:hover .playhead-handle {
  transform: scale(1.2);
}
</style>
