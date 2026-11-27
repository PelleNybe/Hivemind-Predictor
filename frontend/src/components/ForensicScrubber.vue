<template>
  <div class="forensic-scrubber">
    <div class="scrubber-header">
      <h3><span class="icon">🔍</span> ReportAgent Forensics</h3>
      <span v-if="loading" class="status analyzing">Analyzing...</span>
      <span v-else class="status ready">Ready</span>
    </div>

    <div class="scrubber-controls">
      <input
        type="range"
        v-model="scrubIndex"
        :min="0"
        :max="Math.max(0, timelinePoints.length - 1)"
        step="1"
        aria-label="Timeline Scrubber"
        @input="debouncedFetch"
        :disabled="timelinePoints.length === 0"
      />
      <div class="time-display" v-if="timelinePoints.length > 0">
        {{ formatTime(timelinePoints[scrubIndex]) }}
      </div>
      <div class="time-display" v-else>No timeline data available yet.</div>
    </div>

    <div class="narration-panel">
      <div v-if="error" class="error">{{ error }}</div>
      <div
        v-else-if="narration"
        class="narration-content"
        v-html="sanitizedNarration"
      ></div>
      <div v-else class="placeholder">
        Drag the timeline scrubber to generate a forensic analysis of the
        simulation's state at that exact moment.
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onBeforeUnmount } from 'vue';
import DOMPurify from 'dompurify';
import { marked } from 'marked';
import api from '../api';

const props = defineProps({
  simulationId: {
    type: String,
    required: true,
  },
  // Optionally pass in an array of ISO timestamps from the parent's action logs
  availableTimestamps: {
    type: Array,
    default: () => [],
  },
});

const scrubIndex = ref(0);
const loading = ref(false);
const error = ref('');
const narration = ref('');

let debounceTimer = null;

// Sort timestamps chronologically
const timelinePoints = computed(() => {
  return [...props.availableTimestamps].sort(
    (a, b) => new Date(a) - new Date(b)
  );
});

const sanitizedNarration = computed(() => {
  if (!narration.value) return '';
  return DOMPurify.sanitize(marked(narration.value));
});

const formatTime = (isoString) => {
  if (!isoString) return '';
  const d = new Date(isoString);
  return d.toLocaleString();
};

const debouncedFetch = () => {
  if (timelinePoints.value.length === 0) return;

  loading.value = true;
  error.value = '';

  if (debounceTimer) clearTimeout(debounceTimer);

  debounceTimer = setTimeout(async () => {
    try {
      const timestamp = timelinePoints.value[scrubIndex.value];
      const response = await api.get(
        `/api/simulations/${props.simulationId}/forensics`,
        {
          params: { timestamp },
        }
      );

      if (response.data && response.data.success) {
        narration.value = response.data.narration;
      } else {
        throw new Error(response.data?.error || 'Analysis failed');
      }
    } catch (err) {
      console.error('Forensic error:', err);
      error.value =
        err.response?.data?.error || err.message || 'Network error.';
    } finally {
      loading.value = false;
    }
  }, 1000); // 1s debounce to prevent API spam while dragging
};

// Ensure timer is cleaned up
onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer);
});

// Watch for new timestamps and auto-update the slider max if needed
watch(
  () => props.availableTimestamps,
  () => {
    // If we're at the end, optionally auto-scroll to the newest, but usually better to let user scrub freely
  },
  { deep: false }
);
</script>

<style scoped>
.forensic-scrubber {
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
  margin-top: 2rem;
}

.scrubber-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 0.5rem;
}

.scrubber-header h3 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.status {
  font-size: 0.8rem;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
}
.status.ready {
  background: #2ea043;
  color: white;
}
.status.analyzing {
  background: #ffc658;
  color: black;
}

.scrubber-controls {
  margin-bottom: 1.5rem;
}

input[type='range'] {
  -webkit-appearance: none;
  width: 100%;
  background: transparent;
  margin-bottom: 0.5rem;
}

input[type='range']::-webkit-slider-thumb {
  -webkit-appearance: none;
  height: 16px;
  width: 16px;
  border-radius: 50%;
  background: var(--text-primary, #fff);
  cursor: pointer;
  margin-top: -6px;
  box-shadow: 0 0 5px rgba(0, 0, 0, 0.5);
}

input[type='range']::-webkit-slider-runnable-track {
  width: 100%;
  height: 4px;
  cursor: pointer;
  background: var(--border-color, #444);
  border-radius: 2px;
}

input[type='range']:disabled::-webkit-slider-thumb {
  background: var(--border-color, #444);
  cursor: not-allowed;
}

.time-display {
  text-align: center;
  font-family: monospace;
  color: var(--text-secondary, #aaa);
  font-size: 0.9rem;
}

.narration-panel {
  background: var(--bg-darker, #0a0a0a);
  border: 1px solid var(--border-color, #333);
  border-radius: 4px;
  padding: 1rem;
  min-height: 100px;
  font-family: serif;
  line-height: 1.6;
}

.placeholder {
  color: var(--text-secondary, #aaa);
  text-align: center;
  font-style: italic;
  font-family: sans-serif;
}

.error {
  color: #d73a49;
  text-align: center;
}

/* markdown styles within narration */
.narration-content :deep(p) {
  margin-top: 0;
  margin-bottom: 1rem;
}
.narration-content :deep(strong) {
  color: var(--text-primary, #fff);
}
</style>
