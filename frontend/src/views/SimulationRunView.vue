<template>
  <div class="main-view">
    <!-- Header -->
    <header class="app-header">
      <div class="header-left">
        <GlitchText
          class="brand"
          role="button"
          tabindex="0"
          aria-label="Go to Home"
          @click="router.push('/')"
          @keydown.enter.prevent="router.push('/')"
          @keydown.space.prevent="router.push('/')"
          text="HIVEMIND PREDICTOR"
        />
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
        <div class="workflow-step">
          <span class="step-num">Step 3/5</span>
          <span class="step-name">Live Multi-Agent Simulation</span>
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
          :currentPhase="3"
          :isSimulating="isSimulating"
          @refresh="refreshGraph"
          @toggle-maximize="toggleMaximize('graph')"
        />
      </div>

      <!-- Right Panel: Step3 Live Multi-Agent Simulation -->
      <div class="panel-wrapper right" :style="rightPanelStyle">
        <Step3Simulation
          :simulationId="currentSimulationId"
          :maxRounds="maxRounds"
          :minutesPerRound="minutesPerRound"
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
import {
  ref,
  computed,
  onMounted,
  onUnmounted,
  watch,
  shallowRef,
  triggerRef,
} from 'vue';
import { useRoute, useRouter } from 'vue-router';
import GlitchText from '../components/GlitchText.vue';
import GraphPanel from '../components/GraphPanel.vue';
import Step3Simulation from '../components/Step3Simulation.vue';
import { getProject, getGraphData } from '../api/graph';
import {
  getSimulation,
  getSimulationConfig,
  stopSimulation,
  closeSimulationEnv,
  getEnvStatus,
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
// Directly during initialization from query Parameter acquisition maxRounds, ensuring that the subcomponent can get the value immediately
const maxRounds = ref(
  route.query.maxRounds ? parseInt(route.query.maxRounds) : null
);
const minutesPerRound = ref(30); // Default every round30minute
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
  if (currentStatus.value === 'completed') return 'Completed';
  return 'Running';
});

const isSimulating = computed(() => currentStatus.value === 'processing');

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
  if (systemLogs.value.length > 200) {
    systemLogs.value.splice(0, systemLogs.value.length - 200);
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

const handleGoBack = async () => {
  // on Reverting to Phase 2 Before, close the running simulation
  addLog('SYSTEM READY to Reverting to Phase 2, closing simulation...');

  // Stop polling
  stopGraphRefresh();

  try {
    // First try to shut down the simulation environment gracefully
    const envStatusRes = await getEnvStatus({
      simulation_id: currentSimulationId.value,
    });

    if (envStatusRes.success && envStatusRes.data?.env_alive) {
      addLog('Closing simulation environment...');
      try {
        await closeSimulationEnv({
          simulation_id: currentSimulationId.value,
          timeout: 10,
        });
        addLog('✓ The simulation environment is closed');
        // eslint-disable-next-line no-unused-vars
      } catch (closeErr) {
        addLog(
          `Failed to close the simulation environment, try to force stop...`
        );
        try {
          await stopSimulation({ simulation_id: currentSimulationId.value });
          addLog('✓ Simulation has been forced to stop');
        } catch (stopErr) {
          addLog(`Forced stop failed: ${stopErr.message}`);
        }
      }
    } else {
      // The environment is not running, check if the process needs to be stopped
      if (isSimulating.value) {
        addLog('Stopping simulation process...');
        try {
          await stopSimulation({ simulation_id: currentSimulationId.value });
          addLog('✓ Simulation has stopped');
        } catch (err) {
          addLog(`Stop simulation failed: ${err.message}`);
        }
      }
    }
  } catch (err) {
    addLog(`Checking simulation status failed: ${err.message}`);
  }

  // Return to Step 2 (Environment & Persona Setup)
  router.push({
    name: 'Simulation',
    params: { simulationId: currentSimulationId.value },
  });
};

const handleNextStep = () => {
  // Step3Simulation The component will directly handle report generation and routing jumps
  // This method is only a backup
  addLog('Engaging Phase 4: Analytics & Reporting');
};

// --- Data Logic ---
const loadSimulationData = async () => {
  try {
    addLog(`Load simulation data: ${currentSimulationId.value}`);

    // get simulation information
    const simRes = await getSimulation(currentSimulationId.value);
    if (simRes.success && simRes.data) {
      const simData = simRes.data;

      // get simulation config to get minutes_per_round
      try {
        const configRes = await getSimulationConfig(currentSimulationId.value);
        if (
          configRes.success &&
          configRes.data?.time_config?.minutes_per_round
        ) {
          minutesPerRound.value = configRes.data.time_config.minutes_per_round;
          addLog(
            `Time configuration: every round ${minutesPerRound.value} minute`
          );
        }
        // eslint-disable-next-line no-unused-vars
      } catch (configErr) {
        addLog(
          `Failed to obtain time configuration, use default value: ${minutesPerRound.value}minute/wheel`
        );
      }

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
  // Auto refresh does not show full screen when simulating loading, to avoid flickering
  // Shown on manual refresh or initial load loading
  if (!isSimulating.value) {
    graphLoading.value = true;
  }

  try {
    const res = await getGraphData(graphId);
    if (res.success) {
      graphData.value = res.data;
      if (!isSimulating.value) {
        addLog('Spectrum data loaded successfully');
      }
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

// --- Auto Refresh Logic ---
let graphRefreshTimer = null;

const startGraphRefresh = () => {
  if (graphRefreshTimer) return;
  addLog('Enable real-time map refresh (30s)');
  // Refresh once immediately, then every30Refresh in seconds
  graphRefreshTimer = setInterval(refreshGraph, 30000);
};

const stopGraphRefresh = () => {
  if (graphRefreshTimer) {
    clearInterval(graphRefreshTimer);
    graphRefreshTimer = null;
    addLog('Stop the real-time refresh of the map');
  }
};

watch(
  isSimulating,
  (newValue) => {
    if (newValue) {
      startGraphRefresh();
    } else {
      stopGraphRefresh();
    }
  },
  { immediate: true }
);

onMounted(() => {
  addLog('SimulationRunView initialization');

  // Record maxRounds configuration (value has been initialized from query Parameter acquisition)
  if (maxRounds.value) {
    addLog(`Custom simulation rounds: ${maxRounds.value}`);
  }

  loadSimulationData();
});

onUnmounted(() => {
  stopGraphRefresh();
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

.header-center {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.brand {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: 1px;
  cursor: pointer;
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
