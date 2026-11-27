<template>
  <!-- eslint-disable vue/no-v-html -->
  <div class="comparison-view">
    <div class="header">
      <h1 class="title">Simulation A/B Comparison</h1>
      <button class="back-btn" @click="$router.push('/')">
        ← Back to Home
      </button>
    </div>

    <div class="selection-area" v-if="!simA || !simB">
      <div class="selector">
        <h3>Select Simulation A</h3>
        <select v-model="selectedA">
          <option v-for="sim in history" :key="sim.id" :value="sim.id">
            {{ sim.name || sim.id }}
          </option>
        </select>
      </div>
      <div class="selector">
        <h3>Select Simulation B</h3>
        <select v-model="selectedB">
          <option v-for="sim in history" :key="sim.id" :value="sim.id">
            {{ sim.name || sim.id }}
          </option>
        </select>
      </div>
      <button
        class="compare-btn"
        @click="loadComparisons"
        :disabled="!selectedA || !selectedB || selectedA === selectedB"
      >
        Compare
      </button>
    </div>

    <div class="comparison-grid" v-else>
      <div class="col-a">
        <h2 class="sim-title">Simulation A: {{ simA.name || simA.id }}</h2>
        <div class="sim-stats">
          <p>Status: {{ simA.status }}</p>
          <p>Total Rounds: {{ simA.rounds }}</p>
          <p>Total Agents: {{ simA.agents }}</p>
        </div>
        <!-- eslint-disable-next-line vue/no-v-html -->
        <div class="sim-report" v-html="DOMPurify.sanitize(simA.report)"></div>
      </div>

      <div class="col-b">
        <h2 class="sim-title">Simulation B: {{ simB.name || simB.id }}</h2>
        <div class="sim-stats">
          <p>Status: {{ simB.status }}</p>
          <p>Total Rounds: {{ simB.rounds }}</p>
          <p>Total Agents: {{ simB.agents }}</p>
        </div>
        <!-- eslint-disable-next-line vue/no-v-html -->
        <div class="sim-report" v-html="DOMPurify.sanitize(simB.report)"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { shallowRef, ref, onMounted } from 'vue';
import DOMPurify from 'dompurify';
import { marked } from 'marked';
import { useRouter } from 'vue-router';

// eslint-disable-next-line no-unused-vars
const router = useRouter();

const history = shallowRef([]);
const selectedA = ref('');
const selectedB = ref('');

const simA = ref(null);
const simB = ref(null);

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:5001';

onMounted(async () => {
  try {
    const res = await fetch(`${BACKEND_URL}/api/simulation/history`);
    const data = await res.json();
    if (data.success) {
      history.value = data.data || [];
    }
  } catch (e) {
    console.error('Failed to fetch history:', e);
  }
});

const loadComparisons = async () => {
  try {
    const [resA, resB] = await Promise.all([
      fetch(
        `${BACKEND_URL}/api/simulation/${selectedA.value}/run-status/detail`
      ),
      fetch(
        `${BACKEND_URL}/api/simulation/${selectedB.value}/run-status/detail`
      ),
    ]);

    const dataA = await resA.json();
    const dataB = await resB.json();

    const [reportResA, reportResB] = await Promise.all([
      fetch(`${BACKEND_URL}/api/report/by-simulation/${selectedA.value}`),
      fetch(`${BACKEND_URL}/api/report/by-simulation/${selectedB.value}`),
    ]);

    let reportA = 'No report available for this simulation yet.';
    if (reportResA.ok) {
      const reportDataA = await reportResA.json();
      if (reportDataA.success && reportDataA.data && reportDataA.data.content) {
        reportA = DOMPurify.sanitize(
          await marked.parse(reportDataA.data.content)
        );
      }
    }

    let reportB = 'No report available for this simulation yet.';
    if (reportResB.ok) {
      const reportDataB = await reportResB.json();
      if (reportDataB.success && reportDataB.data && reportDataB.data.content) {
        reportB = DOMPurify.sanitize(
          await marked.parse(reportDataB.data.content)
        );
      }
    }

    simA.value = {
      id: selectedA.value,
      name:
        dataA.data?.name ||
        history.value.find((h) => h.id === selectedA.value)?.name,
      status: dataA.data?.status || 'Unknown',
      rounds: dataA.data?.current_round || 0,
      agents: dataA.data?.total_actions || 0,
      report: reportA,
    };

    simB.value = {
      id: selectedB.value,
      name:
        dataB.data?.name ||
        history.value.find((h) => h.id === selectedB.value)?.name,
      status: dataB.data?.status || 'Unknown',
      rounds: dataB.data?.current_round || 0,
      agents: dataB.data?.total_actions || 0,
      report: reportB,
    };
  } catch (e) {
    console.error('Failed to load comparisons:', e);
  }
};
</script>

<style scoped>
.comparison-view {
  padding: 40px;
  max-width: 1400px;
  margin: 0 auto;
  font-family: var(--font-sans);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
}

.title {
  font-size: 2rem;
  font-weight: bold;
}

.back-btn {
  background: var(--black);
  color: var(--white);
  border: none;
  padding: 10px 20px;
  cursor: pointer;
  font-family: var(--font-mono);
}

.selection-area {
  display: flex;
  gap: 20px;
  align-items: flex-end;
  background-color: var(--bg-secondary);
  padding: 30px;
  border: 1px solid var(--border);
}

.selector {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.selector select {
  padding: 10px;
  border: 1px solid var(--border);
  font-family: var(--font-mono);
}

.compare-btn {
  background: var(--black);
  color: var(--white);
  border: none;
  padding: 10px 30px;
  height: 40px;
  cursor: pointer;
  font-weight: bold;
}

.compare-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.comparison-grid {
  display: flex;
  gap: 40px;
}

.col-a,
.col-b {
  flex: 1;
  border: 1px solid var(--border);
  padding: 20px;
}

.sim-title {
  font-size: 1.2rem;
  margin-bottom: 20px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 10px;
}

.sim-stats {
  font-family: var(--font-mono);
  font-size: 0.9rem;
  background-color: var(--bg-secondary);
  padding: 15px;
  margin-bottom: 20px;
}

.sim-report {
  line-height: 1.6;
}
</style>
