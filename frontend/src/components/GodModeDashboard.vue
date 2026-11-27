<template>
  <div class="god-mode-dashboard">
    <div class="dashboard-header">
      <h3><span class="icon">⚡</span> God Mode Parameters</h3>
      <div
        class="status-indicator"
        :class="{ synced: isSynced, syncing: isSyncing, error: hasError }"
      >
        {{ syncStatusText }}
      </div>
    </div>

    <div class="sliders-container">
      <div class="slider-group">
        <label>
          <span>Information Propagation Speed</span>
          <span class="value">{{ localParams.info_propagation_speed }}</span>
        </label>
        <input
          type="range"
          v-model.number="localParams.info_propagation_speed"
          min="0"
          max="100"
          step="1"
          aria-label="Information Propagation Speed"
          @input="debouncedUpdate"
        />
        <div class="scale-labels"><span>Slow</span><span>Fast</span></div>
      </div>

      <div class="slider-group">
        <label>
          <span>Global Panic / Anxiety Level</span>
          <span class="value">{{ localParams.global_panic_level }}</span>
        </label>
        <input
          type="range"
          v-model.number="localParams.global_panic_level"
          min="0"
          max="100"
          step="1"
          aria-label="Global Panic Level"
          @input="debouncedUpdate"
        />
        <div class="scale-labels"><span>Calm</span><span>Hysteria</span></div>
      </div>

      <div class="slider-group">
        <label>
          <span>Resource Scarcity</span>
          <span class="value">{{ localParams.resource_scarcity }}</span>
        </label>
        <input
          type="range"
          v-model.number="localParams.resource_scarcity"
          min="0"
          max="100"
          step="1"
          aria-label="Resource Scarcity"
          @input="debouncedUpdate"
        />
        <div class="scale-labels"><span>Abundant</span><span>Scarce</span></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue';
import api from '../api';

const props = defineProps({
  simulationId: {
    type: String,
    required: true,
  },
});

const localParams = ref({
  info_propagation_speed: 50,
  global_panic_level: 0,
  resource_scarcity: 10,
});

const isSynced = ref(true);
const isSyncing = ref(false);
const hasError = ref(false);
const syncStatusText = ref('Synced');

let debounceTimer = null;

const debouncedUpdate = () => {
  isSynced.value = false;
  hasError.value = false;
  isSyncing.value = true;
  syncStatusText.value = 'Syncing...';

  if (debounceTimer) {
    clearTimeout(debounceTimer);
  }

  debounceTimer = setTimeout(async () => {
    try {
      const response = await api.post(
        `/api/simulations/${props.simulationId}/god-mode`,
        {
          params: localParams.value,
        }
      );

      if (response.data && response.data.success) {
        isSyncing.value = false;
        isSynced.value = true;
        syncStatusText.value = 'Synced';
      } else {
        throw new Error(response.data?.error || 'Update failed');
      }
    } catch (err) {
      console.error('God Mode update error:', err);
      isSyncing.value = false;
      hasError.value = true;
      syncStatusText.value = 'Error';
    }
  }, 500); // 500ms debounce
};

onBeforeUnmount(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer);
  }
});
</script>

<style scoped>
.god-mode-dashboard {
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 2rem;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 0.5rem;
}

.dashboard-header h3 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.status-indicator {
  font-size: 0.8rem;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  background: var(--bg-lighter, #333);
}

.status-indicator.synced {
  background: #2ea043;
  color: white;
}

.status-indicator.syncing {
  background: #ffc658;
  color: black;
}

.status-indicator.error {
  background: #d73a49;
  color: white;
}

.sliders-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
}

.slider-group {
  display: flex;
  flex-direction: column;
}

.slider-group label {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
}

.slider-group .value {
  font-family: monospace;
  background: var(--bg-darker, #0a0a0a);
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
}

input[type='range'] {
  -webkit-appearance: none;
  width: 100%;
  background: transparent;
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

input[type='range']:focus {
  outline: none;
}

.scale-labels {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: var(--text-secondary, #aaa);
  margin-top: 0.25rem;
}
</style>
