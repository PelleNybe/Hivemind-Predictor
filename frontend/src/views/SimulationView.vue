<template>
  <div class="main-view">
    <!-- Header -->
    <header class="app-header">
      <div class="header-left">
        <div
          class="brand"
          role="button"
          tabindex="0"
          aria-label="Go to Home"
          @click="router.push('/')"
          @keydown.enter.prevent="router.push('/')"
          @keydown.space.prevent="router.push('/')"
        >
          HIVEMIND PREDICTOR
        </div>
      </div>

      <div class="header-center">
        <div class="view-switcher">
          <button
            v-for="mode in ['graph', 'split', 'Workbench']"
            :key="mode"
            class="switch-btn"
            :class="{ active: viewMode === mode }"
            :aria-pressed="viewMode === mode"
            @click="viewMode = mode"
          >
            {{
              {
                graph: 'Atlas Node Node',
                split: 'Split View',
                Workbench: 'Workbench',
              }[mode]
            }}
          </button>
        </div>
      </div>

      <div class="header-right">
        <button
          @click="$router.push(`/simulations/${simulationId}/fork`)"
          class="btn-secondary"
          title="Fork this timeline to explore counterfactuals"
        >
          <span class="icon">⑃</span> Fork Timeline
        </button>
        <button
          @click="$router.push(`/simulations/${simulationId}/latent-graph`)"
          class="btn-secondary"
          title="View Graph-Driven Agent Subconscious Network"
        >
          <span class="icon">⚲</span> Latent Subconscious
        </button>
        <div class="workflow-step">
          <span class="step-num">Step 2/5</span>
          <span class="step-name">Environment & Persona Setup</span>
        </div>
        <div class="step-divider"></div>
        <span class="status-indicator" :class="statusClass">
          <span class="dot"></span>
          {{ statusText }}
        </span>
      </div>
    </header>

    <!-- Main Content Area -->
    <main class="content-area">
      <!-- Left Panel: Graph -->
      <div class="panel-wrapper left" :style="leftPanelStyle">
        <GraphPanel
          :graphData="graphData"
          :loading="graphLoading"
          :currentPhase="2"
          @refresh="refreshGraph"
          @toggle-maximize="toggleMaximize('graph')"
        />
      </div>

      <!-- Right Panel: Step2 Environment & Persona Setup -->
      <div class="panel-wrapper right" :style="rightPanelStyle">
        <Step2EnvSetup
          :simulationId="currentSimulationId"
          :projectData="projectData"
          :graphData="graphData"
          :systemLogs="systemLogs"
          @go-back="handleGoBack"
          @next-step="handleNextStep"
          @add-log="addLog"
          @update-status="updateStatus"
        />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, shallowRef, triggerRef } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import GraphPanel from '../components/GraphPanel.vue';
import Step2EnvSetup from '../components/Step2EnvSetup.vue';
import { getProject, getGraphData } from '../api/graph';
import {
  getSimulation,
  stopSimulation,
  getEnvStatus,
  closeSimulationEnv,
} from '../api/simulation';

const route = useRoute();
const router = useRouter();

// Props
// eslint-disable-next-line no-unused-vars
const props = defineProps({
  simulationId: String,
});

// Layout State
const viewMode = ref('split');

// Data State
const currentSimulationId = ref(route.params.simulationId);
const projectData = ref(null);
const graphData = ref(null);
const graphLoading = ref(false);
const systemLogs = shallowRef([]);
const currentStatus = ref('processing'); // processing | completed | error

// --- Computed Layout Styles ---
const leftPanelStyle = computed(() => {
  if (viewMode.value === 'graph')
    return { width: '100%', opacity: 1, transform: 'translateX(0)' };
  if (viewMode.value === 'Workbench')
    return { width: '0%', opacity: 0, transform: 'translateX(-20px)' };
  return { width: '50%', opacity: 1, transform: 'translateX(0)' };
});

const rightPanelStyle = computed(() => {
  if (viewMode.value === 'Workbench')
    return { width: '100%', opacity: 1, transform: 'translateX(0)' };
  if (viewMode.value === 'graph')
    return { width: '0%', opacity: 0, transform: 'translateX(20px)' };
  return { width: '50%', opacity: 1, transform: 'translateX(0)' };
});

// --- Status Computed ---
const statusClass = computed(() => {
  return currentStatus.value;
});

const statusText = computed(() => {
  if (currentStatus.value === 'error') return 'Error';
  if (currentStatus.value === 'completed') return 'Ready';
  return 'Preparing';
});

// --- Helpers ---
const addLog = (msg) => {
  const time =
    new Date().toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    }) +
    '.' +
    new Date().getMilliseconds().toString().padStart(3, '0');
  systemLogs.value.push({ time, msg });
  if (systemLogs.value.length > 100) {
    systemLogs.value.splice(0, systemLogs.value.length - 100);
  }
  triggerRef(systemLogs);
};

const updateStatus = (status) => {
  currentStatus.value = status;
};

// --- Layout Methods ---
const toggleMaximize = (target) => {
  if (viewMode.value === target) {
    viewMode.value = 'split';
  } else {
    viewMode.value = target;
  }
};

const handleGoBack = () => {
  // Return to process page
  if (projectData.value?.project_id) {
    router.push({
      name: 'Process',
      params: { projectId: projectData.value.project_id },
    });
  } else {
    router.push('/');
  }
};

const handleNextStep = (params = {}) => {
  addLog('Engaging Phase 3: Live Multi-Agent Simulation');

  // Record simulation round configuration
  if (params.maxRounds) {
    addLog(`Custom simulation rounds: ${params.maxRounds} wheel`);
  } else {
    addLog('Use automatically configured number of simulation rounds');
  }

  // Build routing parameters
  const routeParams = {
    name: 'SimulationRun',
    params: { simulationId: currentSimulationId.value },
  };

  // If there is a custom number of rounds, pass query Parameter passing
  if (params.maxRounds) {
    routeParams.query = { maxRounds: params.maxRounds };
  }

  // jump to Step 3 page
  router.push(routeParams);
};

// --- Data Logic ---

/**
 * Check and close running simulations
 * When the user starts from Step 3 Return to Step 2 , the default user wants to exit the simulation
 */
const checkAndStopRunningSimulation = async () => {
  if (!currentSimulationId.value) return;

  try {
    // First check whether the simulation environment is alive
    const envStatusRes = await getEnvStatus({
      simulation_id: currentSimulationId.value,
    });

    if (envStatusRes.success && envStatusRes.data?.env_alive) {
      addLog(
        'Detected that the simulation environment is running and is shutting down...'
      );

      // Try to gracefully shut down the simulated environment
      try {
        const closeRes = await closeSimulationEnv({
          simulation_id: currentSimulationId.value,
          timeout: 10, // 10seconds timeout
        });

        if (closeRes.success) {
          addLog('✓ The simulation environment is closed');
        } else {
          addLog(
            `Failed to close simulation environment: ${closeRes.error || 'unknown error'}`
          );
          // If graceful shutdown fails, try forcing a stop
          await forceStopSimulation();
        }
      } catch (closeErr) {
        addLog(`Close simulation environment exception: ${closeErr.message}`);
        // If graceful shutdown exception occurs, try to force stop
        await forceStopSimulation();
      }
    } else {
      // The environment is not running, but the process may still be there, check the simulation status
      const simRes = await getSimulation(currentSimulationId.value);
      if (simRes.success && simRes.data?.status === 'running') {
        addLog('Detected simulation status is running and stopping...');
        await forceStopSimulation();
      }
    }
  } catch (err) {
    // Failure to check the environment status will not affect subsequent processes
    console.warn('Checking simulation status failed:', err);
  }
};

/**
 * Force stop of simulation
 */
const forceStopSimulation = async () => {
  try {
    const stopRes = await stopSimulation({
      simulation_id: currentSimulationId.value,
    });
    if (stopRes.success) {
      addLog('✓ Simulation has been forced to stop');
    } else {
      addLog(
        `Forced stop of simulation failed: ${stopRes.error || 'unknown error'}`
      );
    }
  } catch (err) {
    addLog(`Force stop simulation exception: ${err.message}`);
  }
};

const loadSimulationData = async () => {
  try {
    addLog(`Load simulation data: ${currentSimulationId.value}`);

    // get simulation information
    const simRes = await getSimulation(currentSimulationId.value);
    if (simRes.success && simRes.data) {
      const simData = simRes.data;

      // get project information
      if (simData.project_id) {
        const projRes = await getProject(simData.project_id);
        if (projRes.success && projRes.data) {
          projectData.value = projRes.data;
          addLog(`Project loaded successfully: ${projRes.data.project_id}`);

          // get graph data
          if (projRes.data.graph_id) {
            await loadGraph(projRes.data.graph_id);
          }
        }
      }
    } else {
      addLog(
        `Failed to load simulation data: ${simRes.error || 'unknown error'}`
      );
    }
  } catch (err) {
    addLog(`Loading exception: ${err.message}`);
  }
};

const loadGraph = async (graphId) => {
  graphLoading.value = true;
  try {
    const res = await getGraphData(graphId);
    if (res.success) {
      graphData.value = res.data;
      addLog('Spectrum data loaded successfully');
    }
  } catch (err) {
    addLog(`Failed to load map: ${err.message}`);
  } finally {
    graphLoading.value = false;
  }
};

const refreshGraph = () => {
  if (projectData.value?.graph_id) {
    loadGraph(projectData.value.graph_id);
  }
};

onMounted(async () => {
  addLog('SimulationView initialization');

  // Check and close running simulations (users start from Step 3 upon return)
  await checkAndStopRunningSimulation();

  // Load simulation data
  loadSimulationData();
});
</script>

<style scoped>
.main-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-primary);
  overflow: hidden;
  font-family: 'Space Grotesk', system-ui, sans-serif;
}

/* Header */
.app-header {
  height: 60px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background-color: var(--bg-primary);
  z-index: 100;
  position: relative;
}

.brand {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: 1px;
  cursor: pointer;
}

.header-center {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.view-switcher {
  display: flex;
  background-color: var(--bg-tertiary);
  padding: 4px;
  border-radius: 6px;
  gap: 4px;
}

.switch-btn {
  border: none;
  background: transparent;
  padding: 6px 16px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.switch-btn.active {
  background-color: var(--bg-primary);
  color: var(--text-primary);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.workflow-step {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.step-num {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  color: var(--text-muted);
}

.step-name {
  font-weight: 700;
  color: var(--text-primary);
}

.step-divider {
  width: 1px;
  height: 14px;
  background-color: var(--bg-tertiary);
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ccc;
}

.status-indicator.processing .dot {
  background-color: var(--bg-tertiary);
  animation: pulse 1s infinite;
}
.status-indicator.completed .dot {
  background-color: var(--bg-secondary);
}
.status-indicator.error .dot {
  background: #666666;
}

@keyframes pulse {
  50% {
    opacity: 0.5;
  }
}

/* Content */
.content-area {
  flex: 1;
  display: flex;
  position: relative;
  overflow: hidden;
}

.panel-wrapper {
  height: 100%;
  overflow: hidden;
  transition:
    width 0.4s cubic-bezier(0.25, 0.8, 0.25, 1),
    opacity 0.3s ease,
    transform 0.3s ease;
  will-change: width, opacity, transform;
}

.panel-wrapper.left {
  border-right: 1px solid var(--border-color);
}
</style>
