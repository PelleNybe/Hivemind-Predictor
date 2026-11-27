<template>
  <div class="subconscious-graph-view">
    <div class="header">
      <h2>Latent Intent Discovery</h2>
      <p class="subtitle">Graph-Driven Agent Subconscious Network</p>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Mapping Neural Echoes...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button
        @click="$router.push(`/simulation/${simulationId}`)"
        class="btn-primary"
      >
        Back to Simulation
      </button>
    </div>

    <div v-else class="content-wrapper">
      <div class="graph-container" ref="graphContainer">
        <svg ref="svgElement"></svg>
      </div>
      <div class="legend-panel">
        <h4>Echo Chambers</h4>
        <ul>
          <li v-for="group in uniqueGroups" :key="group">
            <span
              class="color-dot"
              :style="{ backgroundColor: getColor(group) }"
            ></span>
            Faction {{ group }}
          </li>
        </ul>
        <p class="hint">
          Node size represents overall activity. Link thickness represents
          implicit alliance strength.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue';
import { useRoute } from 'vue-router';
import * as d3 from 'd3';
import api from '../api';

const route = useRoute();

const simulationId = ref(route.params.id);
const loading = ref(true);
const error = ref('');
const graphData = ref({ nodes: [], links: [] });

const graphContainer = ref(null);
const svgElement = ref(null);

let simulation; // D3 simulation reference

const uniqueGroups = computed(() => {
  const groups = new Set(graphData.value.nodes.map((n) => n.group));
  return Array.from(groups).sort((a, b) => a - b);
});

// Use theme-compliant D3 categorical colors mapped to dark mode
const colorScale = d3
  .scaleOrdinal()
  .domain([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
  .range([
    '#8884d8',
    '#82ca9d',
    '#ffc658',
    '#ff8042',
    '#0088fe',
    '#00c49f',
    '#ffbb28',
    '#ff8042',
    '#a4de6c',
    '#d0ed57',
  ]);

const getColor = (group) => colorScale(group);

const fetchGraphData = async () => {
  loading.value = true;
  error.value = '';
  try {
    const response = await api.get(
      `/api/simulations/${simulationId.value}/latent-graph`
    );
    if (response.data && response.data.success) {
      graphData.value = response.data.graph;
      // Need short delay for DOM to render the svg element before D3 binding
      setTimeout(renderGraph, 100);
    } else {
      error.value = response.data?.error || 'Failed to fetch latent graph.';
    }
  } catch (err) {
    console.error('Fetch error:', err);
    error.value = err.response?.data?.error || err.message || 'Network error.';
  } finally {
    loading.value = false;
  }
};

const renderGraph = () => {
  if (!svgElement.value || !graphContainer.value) return;

  const width = graphContainer.value.clientWidth;
  const height = graphContainer.value.clientHeight || 600;

  d3.select(svgElement.value).selectAll('*').remove();

  const svg = d3
    .select(svgElement.value)
    .attr('width', width)
    .attr('height', height)
    .attr('viewBox', [0, 0, width, height]);

  // Clone data to avoid mutating Vue reactive state directly in D3 loop
  const nodes = graphData.value.nodes.map((d) => ({ ...d }));
  const links = graphData.value.links.map((d) => ({ ...d }));

  simulation = d3
    .forceSimulation(nodes)
    .force(
      'link',
      d3
        .forceLink(links)
        .id((d) => d.id)
        .distance(100)
    )
    .force('charge', d3.forceManyBody().strength(-300))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force(
      'collide',
      d3.forceCollide().radius((d) => Math.sqrt(d.activity) * 2 + 10)
    );

  const link = svg
    .append('g')
    .attr('stroke', 'var(--border-color, #444)')
    .attr('stroke-opacity', 0.6)
    .selectAll('line')
    .data(links)
    .join('line')
    .attr('stroke-width', (d) => Math.sqrt(d.value));

  const node = svg
    .append('g')
    .attr('stroke', 'var(--bg-surface, #1a1a1a)')
    .attr('stroke-width', 1.5)
    .selectAll('circle')
    .data(nodes)
    .join('circle')
    .attr('r', (d) => Math.max(5, Math.sqrt(d.activity) * 1.5))
    .attr('fill', (d) => getColor(d.group))
    .call(drag(simulation));

  node
    .append('title')
    .text((d) => `${d.id}\nActivity: ${d.activity}\nFaction: ${d.group}`);

  const label = svg
    .append('g')
    .attr('class', 'labels')
    .selectAll('text')
    .data(nodes)
    .join('text')
    .attr('dx', 12)
    .attr('dy', '.35em')
    .attr('fill', 'var(--text-secondary, #aaa)')
    .style('font-size', '12px')
    .text((d) => d.id);

  simulation.on('tick', () => {
    link
      .attr('x1', (d) => d.source.x)
      .attr('y1', (d) => d.source.y)
      .attr('x2', (d) => d.target.x)
      .attr('y2', (d) => d.target.y);

    node
      .attr('cx', (d) => Math.max(20, Math.min(width - 20, d.x)))
      .attr('cy', (d) => Math.max(20, Math.min(height - 20, d.y)));

    label
      .attr('x', (d) => Math.max(20, Math.min(width - 20, d.x)))
      .attr('y', (d) => Math.max(20, Math.min(height - 20, d.y)));
  });
};

const drag = (simulation) => {
  function dragstarted(event) {
    if (!event.active) simulation.alphaTarget(0.3).restart();
    event.subject.fx = event.subject.x;
    event.subject.fy = event.subject.y;
  }

  function dragged(event) {
    event.subject.fx = event.x;
    event.subject.fy = event.y;
  }

  function dragended(event) {
    if (!event.active) simulation.alphaTarget(0);
    event.subject.fx = null;
    event.subject.fy = null;
  }

  return d3
    .drag()
    .on('start', dragstarted)
    .on('drag', dragged)
    .on('end', dragended);
};

onMounted(() => {
  if (!simulationId.value) {
    error.value = 'No simulation ID provided.';
    return;
  }
  fetchGraphData();
});

onBeforeUnmount(() => {
  if (simulation) {
    simulation.stop();
  }
});
</script>

<style scoped>
.subconscious-graph-view {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  color: var(--text-primary, #ffffff);
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
}

.header {
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 1rem;
  flex-shrink: 0;
}

.subtitle {
  color: var(--text-secondary, #aaa);
}

.content-wrapper {
  display: flex;
  flex: 1;
  gap: 1rem;
  min-height: 0;
}

.graph-container {
  flex: 1;
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  overflow: hidden;
  position: relative;
}

.svg-content {
  width: 100%;
  height: 100%;
}

.legend-panel {
  width: 250px;
  background: var(--bg-surface, #1a1a1a);
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.legend-panel h4 {
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border-color, #333);
  padding-bottom: 0.5rem;
}

.legend-panel ul {
  list-style: none;
  padding: 0;
  margin: 0 0 2rem 0;
}

.legend-panel li {
  display: flex;
  align-items: center;
  margin-bottom: 0.75rem;
  font-size: 0.9rem;
}

.color-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  display: inline-block;
  margin-right: 0.75rem;
}

.hint {
  font-size: 0.8rem;
  color: var(--text-secondary, #aaa);
  margin-top: auto;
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

.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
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
