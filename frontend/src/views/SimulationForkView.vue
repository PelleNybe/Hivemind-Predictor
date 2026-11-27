<template>
  <div class="simulation-fork-view">
    <div class="header">
      <h2>Timeline Forking</h2>
      <p class="subtitle">Branch reality to explore counterfactual outcomes</p>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Processing temporal divergence...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button @click="$router.push('/simulations')" class="btn-primary">
        Back to Hub
      </button>
    </div>

    <div v-else class="content-wrapper">
      <div class="split-view">
        <div class="timeline-panel original">
          <div class="panel-header">
            <h3>Prime Timeline ({{ simulationId }})</h3>
            <span class="status-badge" :class="originalStatus">{{
              originalStatus
            }}</span>
          </div>

          <div class="event-list">
            <!-- Placeholder for Prime timeline events -->
            <div class="event-item" v-for="i in 5" :key="'orig' + i">
              <span class="time">T-{{ 6 - i }}</span>
              <span class="desc"
                >Historical event registered in prime reality...</span
              >
            </div>
          </div>
        </div>

        <div class="timeline-panel forked">
          <div class="panel-header">
            <h3 v-if="forkedId">Divergent Timeline ({{ forkedId }})</h3>
            <h3 v-else>Prepare Divergence</h3>
            <span v-if="forkedId" class="status-badge READY">READY</span>
          </div>

          <div v-if="!forkedId" class="fork-controls">
            <p>
              Select an injection vector to diverge from the prime timeline:
            </p>
            <div class="form-group">
              <label>Black Swan Event Injection (Optional)</label>
              <textarea
                v-model="blackSwanEvent"
                placeholder="e.g., 'A sudden market crash causes widespread panic...'"
                rows="4"
                aria-label="Black Swan Event Injection"
              ></textarea>
            </div>
            <button @click="initiateFork" class="btn-primary fork-btn">
              <span class="icon">⑃</span> Initiate Temporal Fork
            </button>
          </div>

          <div v-else class="fork-success">
            <div class="success-icon">✓</div>
            <h4>Divergence Established</h4>
            <p>
              New timeline <strong>{{ forkedId }}</strong> is ready.
            </p>
            <div class="action-buttons">
              <button @click="goToSim(forkedId)" class="btn-primary">
                Enter New Timeline
              </button>
              <button
                @click="$router.push('/simulations')"
                class="btn-secondary"
              >
                Return to Hub
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '../api';

const route = useRoute();
const router = useRouter();

const simulationId = ref(route.params.id);
const forkedId = ref(null);
const loading = ref(false);
const error = ref('');
const originalStatus = ref('COMPLETED');
const blackSwanEvent = ref('');

const initiateFork = async () => {
  loading.value = true;
  error.value = '';
  try {
    const payload = {};
    if (blackSwanEvent.value.trim()) {
      payload.black_swan_event = blackSwanEvent.value.trim();
    }

    const response = await api.post(
      `/api/simulations/${simulationId.value}/fork`,
      payload
    );

    if (response.data && response.data.success) {
      forkedId.value = response.data.data.new_id;
    } else {
      error.value = response.data?.error || 'Failed to fork timeline.';
    }
  } catch (err) {
    console.error('Forking error:', err);
    error.value =
      err.response?.data?.error ||
      err.message ||
      'Network error during fork initiation.';
  } finally {
    loading.value = false;
  }
};

const goToSim = (id) => {
  router.push(`/simulations/${id}`);
};

onMounted(() => {
  if (!simulationId.value) {
    error.value = 'No simulation ID provided.';
  }
});
</script>

<style scoped>
.simulation-fork-view {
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

.split-view {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
}

.timeline-panel {
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
  min-height: 400px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 0.5rem;
}

.status-badge {
  font-size: 0.8rem;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  background: var(--bg-lighter, #333);
}

.status-badge.READY {
  background: #2ea043;
  color: white;
}

.event-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.event-item {
  display: flex;
  gap: 1rem;
  padding: 0.5rem;
  background: var(--bg-darker, #0a0a0a);
  border-radius: 4px;
}

.time {
  color: var(--text-secondary, #aaa);
  font-family: monospace;
}

.form-group {
  margin-bottom: 1.5rem;
}

textarea {
  width: 100%;
  background: var(--bg-darker, #0a0a0a);
  border: 1px solid var(--border-color, #333);
  color: var(--text-primary, #fff);
  padding: 0.75rem;
  border-radius: 4px;
  resize: vertical;
}

.btn-primary {
  background: var(--text-primary, #fff);
  color: var(--bg-surface, #000);
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}

.btn-secondary {
  background: transparent;
  color: var(--text-primary, #fff);
  border: 1px solid var(--border-color, #333);
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
}

.fork-btn {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
}

.fork-success {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
}

.success-icon {
  font-size: 3rem;
  color: #2ea043;
  margin-bottom: 1rem;
}

.action-buttons {
  display: flex;
  gap: 1rem;
  margin-top: 2rem;
}

.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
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
