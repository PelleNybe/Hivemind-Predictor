<template>
  <div class="macro-universe-view">
    <div class="header">
      <h2>Macro-Universe Contagion Hub</h2>
      <p class="subtitle">
        Inter-dimensional event leakage and cross-simulation analysis
      </p>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Scanning the multiverse...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button @click="fetchSimulations" class="btn-primary">Retry</button>
    </div>

    <div v-else class="content-wrapper">
      <div class="simulations-list">
        <h3>Active Dimensions</h3>
        <div
          v-for="sim in simulations"
          :key="sim.simulation_id"
          class="sim-card"
          :class="{
            selected:
              selectedSource === sim.simulation_id ||
              selectedTarget === sim.simulation_id,
          }"
          role="button"
          tabindex="0"
          :aria-label="`Select ${sim.name || sim.simulation_id}`"
          @keydown.enter.prevent="selectSim(sim.simulation_id)"
          @keydown.space.prevent="selectSim(sim.simulation_id)"
          @click="selectSim(sim.simulation_id)"
        >
          <div class="sim-header">
            <h4>{{ sim.name || 'Unnamed Simulation' }}</h4>
            <span class="badge" :class="sim.status">{{ sim.status }}</span>
          </div>
          <p class="sim-id">{{ sim.simulation_id }}</p>
          <div class="selection-indicators">
            <span
              v-if="selectedSource === sim.simulation_id"
              class="indicator source"
              >Source</span
            >
            <span
              v-if="selectedTarget === sim.simulation_id"
              class="indicator target"
              >Target</span
            >
          </div>
        </div>
      </div>

      <div class="contagion-panel">
        <h3>Dimensional Breach Protocol</h3>

        <div class="selection-status">
          <div class="node source-node" :class="{ empty: !selectedSource }">
            <span class="label">Source</span>
            <span class="name">{{
              selectedSourceName || 'Select a simulation'
            }}</span>
          </div>
          <div class="arrow">⟿</div>
          <div class="node target-node" :class="{ empty: !selectedTarget }">
            <span class="label">Target</span>
            <span class="name">{{
              selectedTargetName || 'Select a simulation'
            }}</span>
          </div>
        </div>

        <div class="event-input">
          <label>Specific Contagion Event (Optional)</label>
          <textarea
            v-model="customEvent"
            placeholder="Leave blank to automatically extract the most viral event from the Source."
            rows="4"
            aria-label="Contagion Event"
          ></textarea>
        </div>

        <button
          @click="triggerContagion"
          class="btn-primary breach-btn"
          :disabled="!canTrigger || isBreaching"
        >
          <span v-if="isBreaching" class="spinner-small"></span>
          <span v-else class="icon">🌀</span>
          {{ isBreaching ? 'Breaching...' : 'Trigger Contagion Leak' }}
        </button>

        <div
          v-if="leakResult"
          class="leak-result"
          :class="{ success: leakSuccess, error: !leakSuccess }"
        >
          <h4 v-if="leakSuccess">Breach Successful!</h4>
          <h4 v-else>Breach Failed</h4>
          <p v-if="leakSuccess">
            The following event has leaked into the target reality:
          </p>
          <blockquote v-if="leakSuccess" v-html="sanitizedEvent"></blockquote>
          <p v-if="!leakSuccess">{{ leakError }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import DOMPurify from 'dompurify';
import api from '../api';

const loading = ref(true);
const error = ref('');
const simulations = ref([]);

const selectedSource = ref(null);
const selectedTarget = ref(null);
const customEvent = ref('');
const isBreaching = ref(false);

const leakResult = ref(false);
const leakSuccess = ref(false);
const leakedEventContent = ref('');
const leakError = ref('');

const fetchSimulations = async () => {
  loading.value = true;
  error.value = '';
  try {
    const response = await api.get('/api/simulation/list');
    if (response.data && response.data.success) {
      simulations.value = response.data.data;
    } else {
      throw new Error(response.data?.error || 'Failed to fetch simulations');
    }
  } catch (err) {
    console.error('Fetch error:', err);
    error.value = err.response?.data?.error || err.message;
  } finally {
    loading.value = false;
  }
};

const selectSim = (id) => {
  if (!selectedSource.value) {
    selectedSource.value = id;
  } else if (!selectedTarget.value && id !== selectedSource.value) {
    selectedTarget.value = id;
  } else if (id === selectedSource.value) {
    selectedSource.value = null;
    if (selectedTarget.value) {
      selectedSource.value = selectedTarget.value;
      selectedTarget.value = null;
    }
  } else if (id === selectedTarget.value) {
    selectedTarget.value = null;
  } else {
    // Reset and start over
    selectedSource.value = id;
    selectedTarget.value = null;
  }
  leakResult.value = false;
};

const selectedSourceName = computed(() => {
  return (
    simulations.value.find((s) => s.simulation_id === selectedSource.value)
      ?.name || selectedSource.value
  );
});

const selectedTargetName = computed(() => {
  return (
    simulations.value.find((s) => s.simulation_id === selectedTarget.value)
      ?.name || selectedTarget.value
  );
});

const canTrigger = computed(() => {
  return selectedSource.value && selectedTarget.value;
});

const sanitizedEvent = computed(() => {
  return DOMPurify.sanitize(leakedEventContent.value);
});

const triggerContagion = async () => {
  if (!canTrigger.value) return;

  isBreaching.value = true;
  leakResult.value = false;

  try {
    const payload = {
      source_id: selectedSource.value,
      target_id: selectedTarget.value,
      event_content: customEvent.value.trim(),
    };

    const response = await api.post(
      '/api/simulation/universe/contagion',
      payload
    );

    leakResult.value = true;
    if (response.data && response.data.success) {
      leakSuccess.value = true;
      leakedEventContent.value =
        response.data.leaked_event ||
        customEvent.value ||
        'Viral event extracted and transmitted.';
    } else {
      throw new Error(response.data?.error || 'Breach failed');
    }
  } catch (err) {
    console.error('Breach error:', err);
    leakResult.value = true;
    leakSuccess.value = false;
    leakError.value = err.response?.data?.error || err.message;
  } finally {
    isBreaching.value = false;
  }
};

onMounted(() => {
  fetchSimulations();
});
</script>

<style scoped>
.macro-universe-view {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  color: var(--text-primary, #ffffff);
}

.header {
  margin-bottom: 2rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 1rem;
}

.subtitle {
  color: var(--text-secondary, #aaa);
}

.content-wrapper {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
}

.simulations-list {
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
  height: 600px;
  overflow-y: auto;
}

.sim-card {
  background: var(--bg-darker, #0a0a0a);
  border: 1px solid var(--border-color, #333);
  border-radius: 6px;
  padding: 1rem;
  margin-bottom: 1rem;
  cursor: pointer;
  transition: all 0.2s;
}

.sim-card:focus-visible {
  outline: 2px solid #0088fe;
  outline-offset: 2px;
}

.sim-card:hover {
  border-color: #555;
}

.sim-card.selected {
  border-color: #0088fe;
  background: #001a33;
}

.sim-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.sim-header h4 {
  margin: 0;
}

.badge {
  font-size: 0.7rem;
  padding: 0.2rem 0.4rem;
  border-radius: 4px;
  background: #333;
}
.badge.RUNNING {
  background: #2ea043;
}

.sim-id {
  font-family: monospace;
  font-size: 0.8rem;
  color: var(--text-secondary, #aaa);
  margin: 0 0 0.5rem 0;
}

.selection-indicators {
  display: flex;
  gap: 0.5rem;
}

.indicator {
  font-size: 0.75rem;
  padding: 0.1rem 0.5rem;
  border-radius: 10px;
  font-weight: bold;
}

.indicator.source {
  background: #8884d8;
  color: #fff;
}
.indicator.target {
  background: #82ca9d;
  color: #000;
}

.contagion-panel {
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
}

.selection-status {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 2rem 0;
  padding: 1rem;
  background: var(--bg-darker, #0a0a0a);
  border-radius: 8px;
}

.node {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  text-align: center;
  padding: 1rem;
  border-radius: 4px;
}

.node.empty {
  opacity: 0.5;
  border: 1px dashed var(--border-color, #444);
}

.node.source-node {
  background: rgba(136, 132, 216, 0.1);
  border: 1px solid #8884d8;
}
.node.target-node {
  background: rgba(130, 202, 157, 0.1);
  border: 1px solid #82ca9d;
}

.label {
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 0.5rem;
}

.name {
  font-weight: bold;
  word-break: break-all;
}

.arrow {
  font-size: 2rem;
  color: #ffc658;
  padding: 0 1rem;
}

.event-input {
  margin-bottom: 2rem;
}

textarea {
  width: 100%;
  background: var(--bg-darker, #0a0a0a);
  border: 1px solid var(--border-color, #333);
  color: var(--text-primary, #fff);
  padding: 0.75rem;
  border-radius: 4px;
  resize: vertical;
  margin-top: 0.5rem;
}

.btn-primary {
  background: var(--text-primary, #fff);
  color: var(--bg-surface, #000);
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
  width: 100%;
}

.btn-primary:disabled {
  background: #555;
  color: #888;
  cursor: not-allowed;
}

.breach-btn {
  font-size: 1.1rem;
  padding: 1rem;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
}

.spinner-small {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(0, 0, 0, 0.2);
  border-top-color: #000;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.leak-result {
  margin-top: 2rem;
  padding: 1rem;
  border-radius: 4px;
  border-left: 4px solid;
}

.leak-result.success {
  background: rgba(46, 160, 67, 0.1);
  border-color: #2ea043;
}

.leak-result.error {
  background: rgba(215, 58, 73, 0.1);
  border-color: #d73a49;
}

blockquote {
  margin: 1rem 0 0 0;
  padding: 1rem;
  background: var(--bg-darker, #0a0a0a);
  border-left: 2px solid var(--text-primary, #fff);
  font-style: italic;
}

.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--border-color, #333);
  border-top-color: var(--text-primary, #fff);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
