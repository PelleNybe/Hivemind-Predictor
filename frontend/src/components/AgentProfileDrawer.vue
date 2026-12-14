<template>
  <Transition name="slide-panel">
    <div
      v-if="isOpen"
      class="agent-profile-drawer"
      role="dialog"
      aria-labelledby="agent-name-title"
      aria-modal="true"
      @click.stop
    >
      <div class="drawer-header" role="banner">
        <div class="header-left">
          <div class="agent-avatar">
            {{ (agent.name || 'A')[0].toUpperCase() }}
          </div>
          <div class="agent-titles">
            <h2 class="agent-name" id="agent-name-title">@{{ agent.name }}</h2>
            <div class="agent-role">
              {{ agent.persona || 'Unknown Entity' }}
            </div>
          </div>
          <button
            class="export-btn"
            @click="exportAgentData"
            title="Export Agent Data"
          >
            <svg
              viewBox="0 0 24 24"
              width="14"
              height="14"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="7 10 12 15 17 10"></polyline>
              <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            EXPORT
          </button>
        </div>
        <button class="close-btn" aria-label="Close drawer" @click="close">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      <div class="drawer-content" role="region" aria-label="Agent Details">
        <!-- Radar Chart Section -->
        <div class="section">
          <h3 class="section-title">PSYCHOLOGICAL PROFILE</h3>
          <div
            class="radar-container"
            aria-label="Agent Cognitive State Radar Chart"
            role="img"
            ref="radarContainer"
          ></div>
        </div>
        <!-- Stats Grid -->
        <div class="section">
          <h3 class="section-title">CURRENT STATE</h3>
          <div class="stats-grid">
            <div class="stat-box">
              <span class="stat-label">INFLUENCE</span>
              <span class="stat-value mono">{{
                cognitiveState?.influence !== undefined
                  ? Math.floor(cognitiveState.influence)
                  : 0
              }}</span>
            </div>
            <div class="stat-box">
              <span class="stat-label">MEMORY NODES</span>
              <span class="stat-value mono">{{
                cognitiveState?.memory_nodes !== undefined
                  ? cognitiveState.memory_nodes
                  : 0
              }}</span>
            </div>
            <div class="stat-box">
              <span class="stat-label">POLARIZATION</span>
              <span class="stat-value mono">{{
                cognitiveState?.polarization !== undefined
                  ? cognitiveState.polarization.toFixed(2)
                  : '0.00'
              }}</span>
            </div>
          </div>
        </div>
        <!-- Bio / Description -->
        <div class="section">
          <div
            style="
              display: flex;
              justify-content: space-between;
              align-items: center;
              margin-bottom: 8px;
            "
          >
            <h3 class="section-title" style="margin: 0">BIOGRAPHY / PERSONA</h3>
            <button
              @click="toggleEditMode"
              class="action-btn secondary"
              style="font-size: 10px; padding: 2px 6px"
            >
              {{ isEditing ? 'CANCEL' : 'EDIT (GOD MODE)' }}
            </button>
          </div>
          <div v-if="isEditing" class="edit-form">
            <textarea
              aria-label="Background"
              v-model="editForm.background"
              rows="4"
              style="
                width: 100%;
                margin-bottom: 8px;
                font-family: inherit;
                font-size: 12px;
                padding: 4px;
              "
              placeholder="Enter Background/Description..."
            ></textarea>
            <textarea
              aria-label="Cognitive State"
              v-model="editForm.personality"
              rows="2"
              style="
                width: 100%;
                margin-bottom: 8px;
                font-family: inherit;
                font-size: 12px;
                padding: 4px;
              "
              placeholder="Enter Personality traits..."
            ></textarea>
            <textarea
              aria-label="Current Goal"
              v-model="editForm.goals"
              rows="2"
              style="
                width: 100%;
                margin-bottom: 8px;
                font-family: inherit;
                font-size: 12px;
                padding: 4px;
              "
              placeholder="Enter Goals..."
            ></textarea>
            <button
              class="action-btn primary"
              style="width: 100%; padding: 4px"
              @click="saveAgentProfile"
              :disabled="isSaving"
            >
              {{ isSaving ? 'SAVING...' : 'SAVE CHANGES' }}
            </button>
          </div>
          <p v-else class="agent-bio">
            {{
              agent.description ||
              agent.background ||
              'No detailed background available.'
            }}
          </p>
        </div>
        <!-- Recent Memory Stream -->
        <div class="section">
          <h3 class="section-title">MEMORY STREAM</h3>
          <div class="memory-stream">
            <template
              v-if="
                cognitiveState?.recent_memories &&
                cognitiveState.recent_memories.length > 0
              "
            >
              <div
                class="memory-item"
                v-for="(mem, i) in cognitiveState.recent_memories"
                :key="'mem-' + i"
              >
                <div class="memory-node"></div>
                <div class="memory-text">
                  {{ mem.length > 100 ? mem.substring(0, 100) + '...' : mem }}
                </div>
              </div>
            </template>
            <template v-else>
              <div class="memory-item">
                <div class="memory-node"></div>
                <div class="memory-text">No recent memories available.</div>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>
<script setup>
import { ref, watch, onMounted, nextTick } from 'vue';
import * as d3 from 'd3';
import { useRoute } from 'vue-router';
const route = useRoute();
const isEditing = ref(false);
const isSaving = ref(false);
const editForm = ref({ background: '', personality: '', goals: '' });
const props = defineProps({
  isOpen: { type: Boolean, default: false },
  agent: { type: Object, default: () => ({ name: 'Unknown' }) },
});
const cognitiveState = ref(null);
const fetchCognitiveState = async () => {
  if (!props.agent || !props.agent.name || !props.isOpen) return;
  // Extract simulation_id from URL since this component doesn't get it as prop directly
  const match = window.location.pathname.match(/\/simulation\/([^/]+)/);
  if (!match) return;
  const simId = match[1];
  const { API_BASE_URL } = await import('../api');
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/simulation/${simId}/agent/${props.agent.name}/cognitive_state`
    );
    const data = await response.json();
    if (data.success) {
      cognitiveState.value = data;
    }
  } catch (err) {
    console.error('Failed to fetch cognitive state', err);
  }
};
watch(
  () => props.isOpen,
  (newVal) => {
    if (newVal) {
      fetchCognitiveState();
      nextTick(() => {
        drawRadar();
      });
    }
  }
);
watch(
  () => cognitiveState.value,
  () => {
    if (props.isOpen) {
      nextTick(() => {
        drawRadar();
      });
    }
  },
  { deep: true }
);
watch(
  () => cognitiveState.value,
  () => {
    if (props.isOpen) {
      nextTick(() => {
        drawRadar();
      });
    }
  },
  { deep: true }
);
const emit = defineEmits(['close', 'update-agent']);
const radarContainer = ref(null);
const toggleEditMode = () => {
  if (!isEditing.value) {
    editForm.value = {
      background: props.agent.description || props.agent.background || '',
      personality: props.agent.personality || '',
      goals: props.agent.goals || '',
    };
  }
  isEditing.value = !isEditing.value;
};
const saveAgentProfile = async () => {
  const simulationId = route.params.id;
  if (!simulationId) return;
  isSaving.value = true;
  try {
    const { API_BASE_URL } = await import('../api');
    const response = await fetch(
      `${API_BASE_URL}/api/simulation/${simulationId}/agent/${encodeURIComponent(props.agent.id || props.agent.name)}/update`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editForm.value),
      }
    );
    if (response.ok) {
      // Update local state temporarily for UX
      emit('update-agent', {
        ...props.agent,
        description: editForm.value.background,
        background: editForm.value.background,
        personality: editForm.value.personality,
        goals: editForm.value.goals,
      });
      isEditing.value = false;
    } else {
      console.error('Failed to save profile');
    }
  } catch (err) {
    console.error(err);
  } finally {
    isSaving.value = false;
  }
};
const exportAgentData = async () => {
  if (!props.simulationId || !props.agent?.name) return;
  try {
    const res = await fetch(
      `/api/simulation/${props.simulationId}/agent/${props.agent.name}/export`
    );
    const data = await res.json();
    if (data.success && data.data) {
      const blob = new Blob([JSON.stringify(data.data, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${props.agent.name}_trajectory.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } else {
      console.error('Failed to export:', data.error);
    }
  } catch (err) {
    console.error('Export exception:', err);
  }
};

const close = () => {
  isEditing.value = false;
  emit('close');
};
const drawRadar = () => {
  if (!radarContainer.value) return;
  const container = radarContainer.value;
  container.innerHTML = '';
  const width = container.clientWidth;
  const height = 200;
  const margin = 30;
  const radius = Math.min(width, height) / 2 - margin;
  const svg = d3
    .select(container)
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .append('g')
    .attr('transform', 'translate(' + width / 2 + ', ' + height / 2 + ')');
  // Use real psychological data from backend if available
  let data;
  if (cognitiveState.value && cognitiveState.value.radar_data) {
    data = cognitiveState.value.radar_data;
  } else {
    // Fallback psychological data
    data = [
      { axis: 'Openness', value: 0.5 },
      { axis: 'Aggression', value: 0.5 },
      { axis: 'Influence', value: 0.5 },
      { axis: 'Resilience', value: 0.5 },
      { axis: 'Logic', value: 0.5 },
      { axis: 'Emotion', value: 0.5 },
    ];
  }
  const features = data.map((d) => d.axis);
  const numFeatures = features.length;
  const angleSlice = (Math.PI * 2) / numFeatures;
  // Draw grid
  const levels = 4;
  for (let level = 0; level < levels; level++) {
    const levelFactor = radius * ((level + 1) / levels);
    svg
      .selectAll('.levels')
      .data(features)
      .enter()
      .append('line')
      .attr(
        'x1',
        (d, i) => levelFactor * Math.cos(angleSlice * i - Math.PI / 2)
      )
      .attr(
        'y1',
        (d, i) => levelFactor * Math.sin(angleSlice * i - Math.PI / 2)
      )
      .attr(
        'x2',
        (d, i) => levelFactor * Math.cos(angleSlice * (i + 1) - Math.PI / 2)
      )
      .attr(
        'y2',
        (d, i) => levelFactor * Math.sin(angleSlice * (i + 1) - Math.PI / 2)
      )
      .attr('class', 'radar-grid')
      .style('stroke', '#333')
      .style('stroke-dasharray', '2,2');
  }
  // Draw axes
  const axis = svg
    .selectAll('.axis')
    .data(features)
    .enter()
    .append('g')
    .attr('class', 'axis');
  axis
    .append('line')
    .attr('x1', 0)
    .attr('y1', 0)
    .attr('x2', (d, i) => radius * 1.1 * Math.cos(angleSlice * i - Math.PI / 2))
    .attr('y2', (d, i) => radius * 1.1 * Math.sin(angleSlice * i - Math.PI / 2))
    .attr('class', 'radar-axis')
    .style('stroke', '#444');
  axis
    .append('text')
    .attr('class', 'radar-label')
    .text((d) => d)
    .attr('text-anchor', 'middle')
    .attr('dy', '0.35em')
    .attr('x', (d, i) => radius * 1.25 * Math.cos(angleSlice * i - Math.PI / 2))
    .attr('y', (d, i) => radius * 1.25 * Math.sin(angleSlice * i - Math.PI / 2))
    .style('font-size', '9px')
    .style('fill', '#888')
    .style('font-family', 'JetBrains Mono');
  // Draw path
  const line = d3
    .lineRadial()
    .angle((d, i) => i * angleSlice)
    .radius((d) => d.value * radius)
    .curve(d3.curveLinearClosed);
  // Add a duplicate of first point to close shape
  const pathData = data;
  svg
    .append('path')
    .datum(pathData)
    .attr('d', line)
    .style('fill', 'rgba(255, 255, 255, 0.1)')
    .style('stroke', '#fff')
    .style('stroke-width', 1.5);
  // Draw points
  svg
    .selectAll('.radar-point')
    .data(data)
    .enter()
    .append('circle')
    .attr('class', 'radar-point')
    .attr('r', 3)
    .attr(
      'cx',
      (d, i) => radius * d.value * Math.cos(angleSlice * i - Math.PI / 2)
    )
    .attr(
      'cy',
      (d, i) => radius * d.value * Math.sin(angleSlice * i - Math.PI / 2)
    )
    .style('fill', '#fff');
};
watch(
  () => props.isOpen,
  (newVal) => {
    if (newVal) {
      nextTick(() => {
        drawRadar();
      });
    }
  }
);
onMounted(() => {
  if (props.isOpen) {
    nextTick(() => {
      drawRadar();
    });
  }
});
</script>
<style scoped>
/* Feature 5: Agent Profile Drawer */
.agent-profile-drawer {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  width: 400px;
  background-color: #050505;
  border-left: 1px solid var(--border-highlight);
  box-shadow: -10px 0 30px rgba(0, 0, 0, 0.8);
  z-index: 1000;
  display: flex;
  flex-direction: column;
  font-family: 'Space Grotesk', system-ui, sans-serif;
  color: var(--text-primary);
  overflow: hidden;
}
.slide-panel-enter-active,
.slide-panel-leave-active {
  transition: transform 0.4s cubic-bezier(0.1, 0.8, 0.1, 1);
}
.slide-panel-enter-from,
.slide-panel-leave-to {
  transform: translateX(100%);
}
.drawer-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 24px;
  border-bottom: 1px solid var(--border-highlight);
  background: linear-gradient(
    to bottom,
    rgba(255, 255, 255, 0.05),
    transparent
  );
}
.header-left {
  display: flex;
  gap: 16px;
}
.agent-avatar {
  width: 48px;
  height: 48px;
  background-color: var(--bg-primary);
  color: var(--text-primary);
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  font-family: 'JetBrains Mono', monospace;
}
.agent-name {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 4px 0;
}
.agent-role {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.close-btn {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  transition: color 0.2s;
}
.close-btn:hover {
  color: var(--text-primary);
}
.close-btn svg {
  width: 20px;
  height: 20px;
}
.drawer-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}
.drawer-content::-webkit-scrollbar {
  width: 4px;
}
.drawer-content::-webkit-scrollbar-thumb {
  background-color: var(--bg-tertiary);
}
.section {
  margin-bottom: 32px;
}
.section-title {
  font-size: 10px;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 1.5px;
  margin: 0 0 16px 0;
  border-bottom: 1px solid #1a1a1a;
  padding-bottom: 8px;
}
.radar-container {
  width: 100%;
  height: 200px;
  display: flex;
  justify-content: center;
  align-items: center;
}
.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.stat-box {
  background-color: var(--bg-tertiary);
  border: 1px solid var(--border-highlight);
  padding: 12px;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.stat-label {
  font-size: 9px;
  color: var(--text-secondary);
}
.stat-value {
  font-size: 18px;
  color: var(--text-primary);
}
.mono {
  font-family: 'JetBrains Mono', monospace;
}
.agent-bio {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-muted);
  margin: 0;
}
.memory-stream {
  display: flex;
  flex-direction: column;
  gap: 16px;
  border-left: 1px solid var(--border-highlight);
  margin-left: 6px;
}
.memory-item {
  position: relative;
  padding-left: 20px;
}
.memory-node {
  position: absolute;
  left: -4px;
  top: 6px;
  width: 7px;
  height: 7px;
  background-color: var(--bg-secondary);
  border: 2px solid #555;
  border-radius: 50%;
}
.memory-text {
  font-size: 11px;
  font-family: 'JetBrains Mono', monospace;
  color: #777;
}
</style>
