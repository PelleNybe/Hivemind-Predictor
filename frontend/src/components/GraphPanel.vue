<template>
  <div class="graph-panel">
    <div class="panel-header">
      <span class="panel-title">Graph Relationship Visualization</span>
      <!-- top toolbar (Internal Top Right) -->
      <div class="header-tools">
        <button
          class="tool-btn"
          @click="$emit('refresh')"
          :disabled="loading"
          title="Refresh map"
          aria-label="Refresh map"
        >
          <span class="icon-refresh" :class="{ spinning: loading }">↻</span>
          <span class="btn-text">Refresh</span>
        </button>
        <button
          class="tool-btn"
          @click="$emit('toggle-maximize')"
          title="maximize/reduction"
          aria-label="Maximize or Restore"
        >
          <span class="icon-maximize">⛶</span>
        </button>
      </div>
    </div>

    <div class="graph-container" ref="graphContainer">
      <!-- Map visualization -->
      <div v-if="graphData" class="graph-view">
        <svg ref="graphSvg" class="graph-svg"></svg>

        <!-- Under construction/Prompt during simulation -->
        <div
          v-if="currentPhase === 1 || isSimulating"
          class="graph-building-hint"
        >
          <div class="memory-icon-wrapper">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              class="memory-icon"
            >
              <path
                d="M9.5 2A2.5 2.5 0 0 1 12 4.5v15a2.5 2.5 0 0 1-4.96.44 2.5 2.5 0 0 1-2.96-3.08 3 3 0 0 1-.34-5.58 2.5 2.5 0 0 1 1.32-4.24 2.5 2.5 0 0 1 4.44-4.04z"
              />
              <path
                d="M14.5 2A2.5 2.5 0 0 0 12 4.5v15a2.5 2.5 0 0 0 4.96.44 2.5 2.5 0 0 0 2.96-3.08 3 3 0 0 0 .34-5.58 2.5 2.5 0 0 0-1.32-4.24 2.5 2.5 0 0 0-4.44-4.04z"
              />
            </svg>
          </div>
          {{
            isSimulating
              ? 'GraphRAGLong and short-term memory is being updated in real time'
              : 'Updating in real time...'
          }}
        </div>

        <!-- Prompt after simulation ends -->
        <div
          v-if="showSimulationFinishedHint"
          class="graph-building-hint finished-hint"
        >
          <div class="hint-icon-wrapper">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              class="hint-icon"
            >
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="16" x2="12" y2="12"></line>
              <line x1="12" y1="8" x2="12.01" y2="8"></line>
            </svg>
          </div>
          <span class="hint-text"
            >There is still a small amount of content being processed. It is
            recommended to refresh the map manually later.</span
          >
          <button
            class="hint-close-btn"
            @click="dismissFinishedHint"
            title="Close prompt"
            aria-label="Close prompt"
          >
            <svg
              viewBox="0 0 24 24"
              width="14"
              height="14"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>

        <!-- node/Edge details panel -->
        <div v-if="selectedItem" class="detail-panel">
          <div class="detail-panel-header">
            <span class="detail-title">{{
              selectedItem.type === 'node' ? 'Node Details' : 'Relationship'
            }}</span>
            <span
              v-if="selectedItem.type === 'node'"
              class="detail-type-badge"
              :style="{ background: selectedItem.color, color: '#fff' }"
            >
              {{ selectedItem.entityType }}
            </span>
            <button
              class="detail-close"
              aria-label="Close details"
              @click="closeDetailPanel"
            >
              ×
            </button>
          </div>

          <!-- Node details -->
          <div v-if="selectedItem.type === 'node'" class="detail-content">
            <div class="detail-row">
              <span class="detail-label">Name:</span>
              <span class="detail-value">{{ selectedItem.data.name }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">UUID:</span>
              <span class="detail-value uuid-text">{{
                selectedItem.data.uuid
              }}</span>
            </div>
            <div class="detail-row" v-if="selectedItem.data.created_at">
              <span class="detail-label">Created:</span>
              <span class="detail-value">{{
                formatDateTime(selectedItem.data.created_at)
              }}</span>
            </div>

            <!-- Properties -->
            <div
              class="detail-section"
              v-if="
                selectedItem.data.attributes &&
                Object.keys(selectedItem.data.attributes).length > 0
              "
            >
              <div class="section-title">Properties:</div>
              <div class="properties-list">
                <div
                  v-for="(value, key) in selectedItem.data.attributes"
                  :key="key"
                  class="property-item"
                >
                  <span class="property-key">{{ key }}:</span>
                  <span class="property-value">{{ value || 'None' }}</span>
                </div>
              </div>
            </div>

            <!-- Summary -->
            <div class="detail-section" v-if="selectedItem.data.summary">
              <div class="section-title">Summary:</div>
              <div class="summary-text">{{ selectedItem.data.summary }}</div>
            </div>

            <!-- Labels -->
            <div
              class="detail-section"
              v-if="
                selectedItem.data.labels && selectedItem.data.labels.length > 0
              "
            >
              <div class="section-title">Labels:</div>
              <div class="labels-list">
                <span
                  v-for="label in selectedItem.data.labels"
                  :key="label"
                  class="label-tag"
                >
                  {{ label }}
                </span>
              </div>
            </div>
          </div>

          <!-- side details -->
          <div v-else class="detail-content">
            <!-- Self-loop group details -->
            <template v-if="selectedItem.data.isSelfLoopGroup">
              <div class="edge-relation-header self-loop-header">
                {{ selectedItem.data.source_name }} - Self Relations
                <span class="self-loop-count"
                  >{{ selectedItem.data.selfLoopCount }} items</span
                >
              </div>

              <div class="self-loop-list">
                <div
                  v-for="(loop, idx) in selectedItem.data.selfLoopEdges"
                  :key="loop.uuid || idx"
                  class="self-loop-item"
                  :class="{ expanded: expandedSelfLoops.has(loop.uuid || idx) }"
                >
                  <div
                    class="self-loop-item-header"
                    @click="toggleSelfLoop(loop.uuid || idx)"
                    role="button"
                    tabindex="0"
                    @keydown.enter.prevent="toggleSelfLoop(loop.uuid || idx)"
                    @keydown.space.prevent="toggleSelfLoop(loop.uuid || idx)"
                    aria-label="Interactive Element"
                  >
                    <span class="self-loop-index">#{{ idx + 1 }}</span>
                    <span class="self-loop-name">{{
                      loop.name || loop.fact_type || 'RELATED'
                    }}</span>
                    <span class="self-loop-toggle">{{
                      expandedSelfLoops.has(loop.uuid || idx) ? '−' : '+'
                    }}</span>
                  </div>

                  <div
                    class="self-loop-item-content"
                    v-show="expandedSelfLoops.has(loop.uuid || idx)"
                  >
                    <div class="detail-row" v-if="loop.uuid">
                      <span class="detail-label">UUID:</span>
                      <span class="detail-value uuid-text">{{
                        loop.uuid
                      }}</span>
                    </div>
                    <div class="detail-row" v-if="loop.fact">
                      <span class="detail-label">Fact:</span>
                      <span class="detail-value fact-text">{{
                        loop.fact
                      }}</span>
                    </div>
                    <div class="detail-row" v-if="loop.fact_type">
                      <span class="detail-label">Type:</span>
                      <span class="detail-value">{{ loop.fact_type }}</span>
                    </div>
                    <div class="detail-row" v-if="loop.created_at">
                      <span class="detail-label">Created:</span>
                      <span class="detail-value">{{
                        formatDateTime(loop.created_at)
                      }}</span>
                    </div>
                    <div
                      v-if="loop.episodes && loop.episodes.length > 0"
                      class="self-loop-episodes"
                    >
                      <span class="detail-label">Episodes:</span>
                      <div class="episodes-list compact">
                        <span
                          v-for="ep in loop.episodes"
                          :key="ep"
                          class="episode-tag small"
                          >{{ ep }}</span
                        >
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </template>

            <!-- Common side details -->
            <template v-else>
              <div class="edge-relation-header">
                {{ selectedItem.data.source_name }} →
                {{ selectedItem.data.name || 'RELATED_TO' }} →
                {{ selectedItem.data.target_name }}
              </div>

              <div class="detail-row">
                <span class="detail-label">UUID:</span>
                <span class="detail-value uuid-text">{{
                  selectedItem.data.uuid
                }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">Label:</span>
                <span class="detail-value">{{
                  selectedItem.data.name || 'RELATED_TO'
                }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">Type:</span>
                <span class="detail-value">{{
                  selectedItem.data.fact_type || 'Unknown'
                }}</span>
              </div>
              <div class="detail-row" v-if="selectedItem.data.fact">
                <span class="detail-label">Fact:</span>
                <span class="detail-value fact-text">{{
                  selectedItem.data.fact
                }}</span>
              </div>

              <!-- Episodes -->
              <div
                class="detail-section"
                v-if="
                  selectedItem.data.episodes &&
                  selectedItem.data.episodes.length > 0
                "
              >
                <div class="section-title">Episodes:</div>
                <div class="episodes-list">
                  <span
                    v-for="ep in selectedItem.data.episodes"
                    :key="ep"
                    class="episode-tag"
                  >
                    {{ ep }}
                  </span>
                </div>
              </div>

              <div class="detail-row" v-if="selectedItem.data.created_at">
                <span class="detail-label">Created:</span>
                <span class="detail-value">{{
                  formatDateTime(selectedItem.data.created_at)
                }}</span>
              </div>
              <div class="detail-row" v-if="selectedItem.data.valid_at">
                <span class="detail-label">Valid From:</span>
                <span class="detail-value">{{
                  formatDateTime(selectedItem.data.valid_at)
                }}</span>
              </div>
            </template>
          </div>
        </div>
      </div>

      <!-- Loading status -->
      <div v-else-if="loading" class="graph-state">
        <div class="loading-spinner"></div>
        <p>Spectrum data loading...</p>
      </div>

      <!-- wait/Empty state -->
      <div v-else class="graph-state">
        <div class="empty-icon">❖</div>
        <p class="empty-text">Waiting for the ontology to be generated...</p>
      </div>
    </div>

    <!-- bottom legend (Bottom Left) -->
    <div v-if="graphData && entityTypes.length" class="graph-legend">
      <span class="legend-title">Entity Types</span>
      <div class="legend-items">
        <div class="legend-item" v-for="type in entityTypes" :key="type.name">
          <span class="legend-dot" :style="{ background: type.color }"></span>
          <span class="legend-label">{{ type.name }}</span>
        </div>
      </div>
    </div>

    <!-- Show edge label switch -->
    <div v-if="graphData" class="edge-labels-toggle">
      <label
        class="toggle-switch"
        tabindex="0"
        @keydown.enter.prevent="showEdgeLabels = !showEdgeLabels"
        @keydown.space.prevent="showEdgeLabels = !showEdgeLabels"
      >
        <input
          aria-label="Toggle node labels"
          type="checkbox"
          v-model="showEdgeLabels"
        />
        <span class="slider"></span>
      </label>
      <span class="toggle-label">Show Edge Labels</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick, computed } from 'vue';
import * as d3 from 'd3';

const props = defineProps({
  graphData: Object,
  loading: Boolean,
  currentPhase: Number,
  isSimulating: Boolean,
});

// eslint-disable-next-line no-unused-vars
const emit = defineEmits(['refresh', 'toggle-maximize']);

const graphContainer = ref(null);
const graphSvg = ref(null);
const selectedItem = ref(null);
const showEdgeLabels = ref(true); // Show edge labels by default
const expandedSelfLoops = ref(new Set()); // expanded self-loop term
const showSimulationFinishedHint = ref(false); // Prompt after simulation ends
const wasSimulating = ref(false); // Tracking whether it was previously in simulation

// Close simulation end prompt
const dismissFinishedHint = () => {
  showSimulationFinishedHint.value = false;
};

// monitor isSimulating Change, detect simulation end
watch(
  () => props.isSimulating,
  (newValue) => {
    if (wasSimulating.value && !newValue) {
      // Change from simulation to non-simulation state, display end prompt
      showSimulationFinishedHint.value = true;
    }
    wasSimulating.value = newValue;
  },
  { immediate: true }
);

// Toggle self-loop item expansion/folded state
const toggleSelfLoop = (id) => {
  const newSet = new Set(expandedSelfLoops.value);
  if (newSet.has(id)) {
    newSet.delete(id);
  } else {
    newSet.add(id);
  }
  expandedSelfLoops.value = newSet;
};

// Computed entity type used in legend
const entityTypes = computed(() => {
  if (!props.graphData?.nodes) return [];
  const typeMap = {};
  // Beautiful color scheme
  const colors = [
    '#444444',
    '#666666',
    '#888888',
    '#aaaaaa',
    '#cccccc',
    '#222222',
    '#555555',
  ];
  for (let i = 0, len = props.graphData.nodes.length; i < len; i++) {
    const node = props.graphData.nodes[i];
    const type = node.type || 'Unknown';
    if (!typeMap[type]) {
      typeMap[type] = {
        name: type,
        count: 0,
        color: colors[Object.keys(typeMap).length % colors.length],
      };
    }
    typeMap[type].count++;
  }
  return Object.values(typeMap);
});

// Format time
const formatDateTime = (dateStr) => {
  if (!dateStr) return '';
  try {
    const date = new Date(dateStr);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
      hour12: true,
    });
  } catch {
    return dateStr;
  }
};

const closeDetailPanel = () => {
  selectedItem.value = null;
  expandedSelfLoops.value = new Set(); // Reset expanded state
};

let currentSimulation = null;
let linkLabelsRef = null;
let linkLabelBgRef = null;

const renderGraph = () => {
  if (!graphSvg.value || !props.graphData) return;

  // Stop previous simulation
  if (currentSimulation) {
    currentSimulation.stop();
  }

  const container = graphContainer.value;
  const width = container.clientWidth;
  const height = container.clientHeight;

  const svg = d3
    .select(graphSvg.value)
    .attr('width', width)
    .attr('height', height)
    .attr('viewBox', `0 0 ${width} ${height}`);

  svg.selectAll('*').remove();

  const nodesData = props.graphData.nodes || [];
  const edgesData = props.graphData.edges || [];

  if (nodesData.length === 0) return;

  // Prep data
  const nodeMap = {};
  nodesData.forEach((n) => (nodeMap[n.uuid] = n));

  const nodes = nodesData.map((n) => ({
    id: n.uuid,
    name: n.name || 'Unnamed',
    type: n.labels?.find((l) => l !== 'Entity') || 'Entity',
    rawData: n,
  }));

  const nodeIds = new Set(nodes.map((n) => n.id));

  // Process edge data and calculate the number and index of edges between the same pair of nodes
  const edgePairCount = {};
  const selfLoopEdges = {}; // Self-loop edges grouped by nodes
  const tempEdges = edgesData.filter(
    (e) => nodeIds.has(e.source_node_uuid) && nodeIds.has(e.target_node_uuid)
  );

  // Count the number of edges between each pair of nodes, collected from ring edges
  tempEdges.forEach((e) => {
    if (e.source_node_uuid === e.target_node_uuid) {
      // Self-loop - collected into array
      if (!selfLoopEdges[e.source_node_uuid]) {
        selfLoopEdges[e.source_node_uuid] = [];
      }
      selfLoopEdges[e.source_node_uuid].push({
        ...e,
        source_name: nodeMap[e.source_node_uuid]?.name,
        target_name: nodeMap[e.target_node_uuid]?.name,
      });
    } else {
      const pairKey = [e.source_node_uuid, e.target_node_uuid].sort().join('_');
      edgePairCount[pairKey] = (edgePairCount[pairKey] || 0) + 1;
    }
  });

  // Record which edge of each pair of nodes is currently processed
  const edgePairIndex = {};
  const processedSelfLoopNodes = new Set(); // Processed self-link points

  const edges = [];

  tempEdges.forEach((e) => {
    const isSelfLoop = e.source_node_uuid === e.target_node_uuid;

    if (isSelfLoop) {
      // from edge - Only one merged self-loop is added to each node
      if (processedSelfLoopNodes.has(e.source_node_uuid)) {
        return; // Processed, skipped
      }
      processedSelfLoopNodes.add(e.source_node_uuid);

      const allSelfLoops = selfLoopEdges[e.source_node_uuid];
      const nodeName = nodeMap[e.source_node_uuid]?.name || 'Unknown';

      edges.push({
        source: e.source_node_uuid,
        target: e.target_node_uuid,
        type: 'SELF_LOOP',
        name: `Self Relations (${allSelfLoops.length})`,
        curvature: 0,
        isSelfLoop: true,
        rawData: {
          isSelfLoopGroup: true,
          source_name: nodeName,
          target_name: nodeName,
          selfLoopCount: allSelfLoops.length,
          selfLoopEdges: allSelfLoops, // Store details of all self-loop edges
        },
      });
      return;
    }

    const pairKey = [e.source_node_uuid, e.target_node_uuid].sort().join('_');
    const totalCount = edgePairCount[pairKey];
    const currentIndex = edgePairIndex[pairKey] || 0;
    edgePairIndex[pairKey] = currentIndex + 1;

    // Determine whether the direction of the edge is consistent with the normalized direction (sourceUUID < TargetUUID
    const isReversed = e.source_node_uuid > e.target_node_uuid;

    // Calculate curvature: when multiple edges are spread out, a single edge is a straight line
    let curvature = 0;
    if (totalCount > 1) {
      // Evenly distributed curvature ensures clear distinction
      // The curvature range increases according to the number of edges. The more edges, the greater the curvature range.
      const curvatureRange = Math.min(1.2, 0.6 + totalCount * 0.15);
      curvature = (currentIndex / (totalCount - 1) - 0.5) * curvatureRange * 2;

      // If the direction of the edge is opposite to the normalized direction, flip the curvature
      // This ensures that all edges are distributed in the same reference system and will not overlap due to different directions.
      if (isReversed) {
        curvature = -curvature;
      }
    }

    edges.push({
      source: e.source_node_uuid,
      target: e.target_node_uuid,
      type: e.fact_type || e.name || 'RELATED',
      name: e.name || e.fact_type || 'RELATED',
      curvature,
      isSelfLoop: false,
      pairIndex: currentIndex,
      pairTotal: totalCount,
      rawData: {
        ...e,
        source_name: nodeMap[e.source_node_uuid]?.name,
        target_name: nodeMap[e.target_node_uuid]?.name,
      },
    });
  });

  // Color scale
  const colorMap = {};
  entityTypes.value.forEach((t) => (colorMap[t.name] = t.color));
  const getColor = (type) => {
    const monochromeColors = {
      Agent: '#ffffff',
      Location: '#aaaaaa',
      Event: '#777777',
      Concept: '#555555',
      default: '#333333',
    };
    return monochromeColors[type] || monochromeColors['default'];
  };

  // Simulation - Dynamically adjust node spacing based on the number of edges
  const simulation = d3
    .forceSimulation(nodes)
    .force(
      'link',
      d3
        .forceLink(edges)
        .id((d) => d.id)
        .distance((d) => {
          // Dynamically adjust the distance based on the number of edges between the pair of nodes
          // basic distance 150, each additional side increases 40
          const baseDistance = 150;
          const edgeCount = d.pairTotal || 1;
          return baseDistance + (edgeCount - 1) * 50;
        })
    )
    .force('charge', d3.forceManyBody().strength(-400))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collide', d3.forceCollide(50))
    // Add gravity towards the center, allowing independent node groups to gather into the central area
    .force('x', d3.forceX(width / 2).strength(0.04))
    .force('y', d3.forceY(height / 2).strength(0.04));

  currentSimulation = simulation;

  const g = svg.append('g');

  // Zoom
  svg.call(
    d3
      .zoom()
      .extent([
        [0, 0],
        [width, height],
      ])
      .scaleExtent([0.1, 4])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      })
  );

  // Links - use path Support curve
  const linkGroup = g.append('g').attr('class', 'links');

  // Calculate curve path
  const getLinkPath = (d) => {
    const sx = d.source.x,
      sy = d.source.y;
    const tx = d.target.x,
      ty = d.target.y;

    // Detect self-loop
    if (d.isSelfLoop) {
      // Self-loop: draw an arc starting from the node and returning
      const loopRadius = 30;
      // Start from the right side of the node and go back in a circle
      const x1 = sx + 8; // Start offset
      const y1 = sy - 4;
      const x2 = sx + 8; // end offset
      const y2 = sy + 4;
      // Use arcs to draw self-loops (sweep-flag=1 clockwise)
      return `M${x1},${y1} A${loopRadius},${loopRadius} 0 1,1 ${x2},${y2}`;
    }

    if (d.curvature === 0) {
      // straight line
      return `M${sx},${sy} L${tx},${ty}`;
    }

    // Calculate curve control points - Dynamically adjust based on edge number and distance
    const dx = tx - sx,
      dy = ty - sy;
    const dist = Math.sqrt(dx * dx + dy * dy);
    // The offset perpendicular to the direction of the connection is calculated based on the distance ratio to ensure that the curve is clearly visible.
    // The more edges there are, the greater the offset is as a proportion of the distance.
    const pairTotal = d.pairTotal || 1;
    const offsetRatio = 0.25 + pairTotal * 0.05; // Base25%, each additional side increases5%
    const baseOffset = Math.max(35, dist * offsetRatio);
    const offsetX = (-dy / dist) * d.curvature * baseOffset;
    const offsetY = (dx / dist) * d.curvature * baseOffset;
    const cx = (sx + tx) / 2 + offsetX;
    const cy = (sy + ty) / 2 + offsetY;

    return `M${sx},${sy} Q${cx},${cy} ${tx},${ty}`;
  };

  // Calculate curve midpoint (for label positioning)
  const getLinkMidpoint = (d) => {
    const sx = d.source.x,
      sy = d.source.y;
    const tx = d.target.x,
      ty = d.target.y;

    // Detect self-loop
    if (d.isSelfLoop) {
      // Self-loop label position: right side of node
      return { x: sx + 70, y: sy };
    }

    if (d.curvature === 0) {
      return { x: (sx + tx) / 2, y: (sy + ty) / 2 };
    }

    // Midpoint of Quadratic Bezier Curve t=0.5
    const dx = tx - sx,
      dy = ty - sy;
    const dist = Math.sqrt(dx * dx + dy * dy);
    const pairTotal = d.pairTotal || 1;
    const offsetRatio = 0.25 + pairTotal * 0.05;
    const baseOffset = Math.max(35, dist * offsetRatio);
    const offsetX = (-dy / dist) * d.curvature * baseOffset;
    const offsetY = (dx / dist) * d.curvature * baseOffset;
    const cx = (sx + tx) / 2 + offsetX;
    const cy = (sy + ty) / 2 + offsetY;

    // Quadratic Bezier curve formula B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2, t=0.5
    const midX = 0.25 * sx + 0.5 * cx + 0.25 * tx;
    const midY = 0.25 * sy + 0.5 * cy + 0.25 * ty;

    return { x: midX, y: midY };
  };

  const link = linkGroup
    .selectAll('path')
    .data(edges)
    .enter()
    .append('path')
    .attr('stroke', '#333333')
    .attr('stroke-width', 1.5)
    .attr('fill', 'none')
    .style('cursor', 'pointer')
    .classed('link', true)
    .on('click', (event, d) => {
      event.stopPropagation();
      setFocus(d.id);

      selectedItem.value = {
        type: 'edge',
        data: d.rawData,
        entityType: d.type,
        color: getColor(d.type),
      };
    })
    .on('mouseenter', (event, d) => {
      if (
        !selectedItem.value ||
        selectedItem.value.data?.uuid !== d.rawData.uuid
      ) {
        if (!selectedItem.value) setFocus(d.id);
        else
          d3.select(event.target)
            .attr('stroke', '#333333')
            .attr('stroke-width', 3);
      }
    })
    .on('mouseleave', (event, d) => {
      if (
        !selectedItem.value ||
        selectedItem.value.data?.uuid !== d.rawData.uuid
      ) {
        if (!selectedItem.value) setFocus(null);
        else
          d3.select(event.target)
            .attr('stroke', '#222222')
            .attr('stroke-width', 2.5);
      }
    });

  // Define missing node group since nodeGroup wasn't declared.
  const nodeGroup = g.append('g').attr('class', 'nodes');

  // Node (circle elements)
  const node = nodeGroup
    .selectAll('circle')
    .data(nodes)
    .enter()
    .append('circle')
    .attr('r', 12)
    .attr('fill', (d) => getColor(d.type))
    .attr('stroke', '#222222')
    .attr('stroke-width', 2.5)
    .style('cursor', 'pointer')
    .classed('node', true)
    .on('click', (event, d) => {
      event.stopPropagation();
      setFocus(d.id);
      selectedItem.value = {
        type: 'node',
        data: d.rawData,
        entityType: d.type,
        color: getColor(d.type),
      };
    })
    .on('mouseenter', (event, d) => {
      if (
        !selectedItem.value ||
        selectedItem.value.data?.uuid !== d.rawData.uuid
      ) {
        if (!selectedItem.value) setFocus(d.id);
        else
          d3.select(event.target)
            .attr('stroke', '#ffffff')
            .attr('stroke-width', 3);
      }
    })
    .on('mouseleave', (event, d) => {
      if (
        !selectedItem.value ||
        selectedItem.value.data?.uuid !== d.rawData.uuid
      ) {
        if (!selectedItem.value) setFocus(null);
        else
          d3.select(event.target)
            .attr('stroke', '#222222')
            .attr('stroke-width', 2.5);
      }
    });

  const linkLabelGroup = g.append('g').attr('class', 'link-labels');

  const linkLabelBg = linkLabelGroup
    .selectAll('rect')
    .data(edges)
    .enter()
    .append('rect')
    .attr('rx', 3)
    .attr('ry', 3)
    .attr('fill', 'rgba(10,10,10,0.95)')
    .style('display', showEdgeLabels.value ? 'block' : 'none');
  linkLabelBgRef = linkLabelBg;

  const linkLabels = linkLabelGroup
    .selectAll('text')
    .data(edges)
    .enter()
    .append('text')
    .attr('text-anchor', 'middle')
    .attr('dominant-baseline', 'central')
    .text((d) => d.label)
    .attr('font-size', '8px')
    .attr('fill', '#aaaaaa')
    .style('display', showEdgeLabels.value ? 'block' : 'none')
    .style('pointer-events', 'none');
  linkLabelsRef = linkLabels;

  // Node Labels

  const nodeLabels = nodeGroup
    .selectAll('text')
    .data(nodes)
    .enter()
    .append('text')
    .attr('dy', 20)
    .attr('text-anchor', 'middle')
    .text((d) => d.label)
    .attr('font-size', '10px')
    .attr('fill', '#ffffff')
    .style('pointer-events', 'none');

  // Feature 1 highlight logic
  const setFocus = (focusNodeId) => {
    if (!focusNodeId) {
      node
        .classed('node-dimmed', false)
        .classed('node-highlighted', false)
        .attr('stroke', '#222222')
        .attr('stroke-width', 2.5);
      linkGroup
        .selectAll('path')
        .classed('link-dimmed', false)
        .classed('link-highlighted', false)
        .attr('stroke', '#333333')
        .attr('stroke-width', 1.5);
      linkLabelBg.attr('fill', 'rgba(10,10,10,0.95)');
      linkLabels.attr('fill', '#aaaaaa');
      return;
    }

    const connected = new Set([focusNodeId]);
    linkGroup.selectAll('path').each(function (l) {
      if (l.source.id === focusNodeId) connected.add(l.target.id);
      if (l.target.id === focusNodeId) connected.add(l.source.id);
    });

    node
      .classed('node-dimmed', (n) => !connected.has(n.id))
      .classed('node-highlighted', (n) => n.id === focusNodeId)
      .attr('stroke', '#222222')
      .attr('stroke-width', 1);

    linkGroup
      .selectAll('path')
      .classed(
        'link-dimmed',
        (l) => l.source.id !== focusNodeId && l.target.id !== focusNodeId
      )
      .classed(
        'link-highlighted',
        (l) => l.source.id === focusNodeId || l.target.id === focusNodeId
      )
      .attr('stroke', '#333333')
      .attr('stroke-width', 1);
  };

  svg.on('click', () => {
    selectedItem.value = null;
    if (typeof setFocus !== 'undefined') setFocus(null);
  });

  simulation.on('tick', () => {
    // Update curve path
    link.attr('d', (d) => getLinkPath(d));

    // Update edge label position (no rotation, clearer horizontal display)
    linkLabels.each(function (d) {
      const mid = getLinkMidpoint(d);
      d3.select(this).attr('x', mid.x).attr('y', mid.y).attr('transform', ''); // Remove rotation, keep level
    });

    // Update edge label background
    linkLabelBg.each(function (d, i) {
      const mid = getLinkMidpoint(d);

      // Optimization: Cache getBBox() result to avoid layout thrashing on every tick
      // This is a significant performance improvement for large graphs
      if (!d._bbox) {
        const textEl = linkLabels.nodes()[i];
        d._bbox = textEl.getBBox();
      }
      const bbox = d._bbox;

      d3.select(this)
        .attr('x', mid.x - bbox.width / 2 - 4)
        .attr('y', mid.y - bbox.height / 2 - 2)
        .attr('width', bbox.width + 8)
        .attr('height', bbox.height + 4)
        .attr('transform', ''); // Remove rotation
    });

    node.attr('cx', (d) => d.x).attr('cy', (d) => d.y);

    nodeLabels.attr('x', (d) => d.x).attr('y', (d) => d.y);
  });

  // Click on an empty space to close the details panel
  svg.on('click', () => {
    selectedItem.value = null;
    node.attr('stroke', '#222222').attr('stroke-width', 2.5);
    linkGroup
      .selectAll('path')
      .attr('stroke', '#333333')
      .attr('stroke-width', 1.5);
    linkLabelBg.attr('fill', 'rgba(10,10,10,0.95)');
    linkLabels.attr('fill', '#aaaaaa');
  });
};

watch(
  () => props.graphData,
  () => {
    nextTick(renderGraph);
  },
  { deep: true }
);

// Monitor edge label display switch
watch(showEdgeLabels, (newVal) => {
  if (linkLabelsRef) {
    linkLabelsRef.style('display', newVal ? 'block' : 'none');
  }
  if (linkLabelBgRef) {
    linkLabelBgRef.style('display', newVal ? 'block' : 'none');
  }
});

const handleResize = () => {
  nextTick(renderGraph);
};

// Watch for new actions to trigger ripple effect
const rippleEffect = (action) => {
  if (!graphSvg.value || !action || !action.agent_id) return;

  const svg = d3.select(graphSvg.value);
  const svgGroup = svg.select('.zoom-group');
  if (svgGroup.empty()) return;

  // Find the node corresponding to the agent
  // The graph nodes might use the agent's UUID or stringified ID. We try to match both.
  const node = svgGroup.selectAll('.node-group').filter((d) => {
    return (
      d.id === action.agent_id ||
      d.id === String(action.agent_id) ||
      (d.metadata && d.metadata.agent_id == action.agent_id)
    );
  });

  if (!node.empty()) {
    // Bring node to front
    node.raise();

    // Add a pulsing circle behind the node
    const pulse = node
      .insert('circle', 'circle')
      .attr('class', 'ripple-pulse')
      .attr('r', 5)
      .style('fill', 'transparent')
      .style('stroke', '#ffaa00')
      .style('stroke-width', 3)
      .style('opacity', 1);

    // Animate the pulse
    pulse
      .transition()
      .duration(1500)
      .ease(d3.easeCubicOut)
      .attr('r', 60)
      .style('opacity', 0)
      .remove();

    // Briefly highlight connected edges
    const edges = svgGroup
      .selectAll('.link')
      .filter((l) => l.source === node.datum() || l.target === node.datum());
    edges
      .transition()
      .duration(200)
      .style('stroke', '#ffaa00')
      .style('stroke-width', 2)
      .transition()
      .duration(1500)
      .style('stroke', (d) =>
        d.type === 'is_friend'
          ? 'rgba(76, 175, 80, 0.4)'
          : 'rgba(100, 100, 100, 0.2)'
      )
      .style('stroke-width', 1);
  }
};

watch(
  () => props.lastAction,
  (newAction) => {
    if (newAction) {
      rippleEffect(newAction);
    }
  },
  { deep: true }
);

onMounted(() => {
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  if (currentSimulation) {
    currentSimulation.stop();
  }
});
</script>

<style scoped>
.graph-panel {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: var(--bg-secondary);
  background-image: radial-gradient(#d0d0d0 1.5px, transparent 1.5px);
  background-size: 24px 24px;
  overflow: hidden;
}

.panel-header {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  padding: 16px 20px;
  z-index: 10;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(
    to bottom,
    rgba(255, 255, 255, 0.95),
    rgba(255, 255, 255, 0)
  );
  pointer-events: none;
}

.panel-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  pointer-events: auto;
}

.header-tools {
  pointer-events: auto;
  display: flex;
  gap: 10px;
  align-items: center;
}

.tool-btn {
  height: 32px;
  padding: 0 12px;
  border: 1px solid var(--border-color);
  background-color: var(--bg-primary);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 0.2s;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.02);
  font-size: 13px;
}

.tool-btn:hover {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--text-muted);
}

.tool-btn .btn-text {
  font-size: 12px;
}

.icon-refresh.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.graph-container {
  width: 100%;
  height: 100%;
}

.graph-view,
.graph-svg {
  width: 100%;
  height: 100%;
  display: block;
}

.graph-state {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.2;
}

/* Monochrome Particle-Flow Neural Network Visualization Styles */
.graph-svg {
  background-color: #050505;
}

.graph-svg circle.node {
  transition: r 0.2s ease-in-out;
}

.graph-svg circle.node:hover {
  r: 12;
}

@keyframes nodeBreathe {
  0% {
    filter: drop-shadow(0 0 2px rgba(255, 255, 255, 0.2));
  }
  50% {
    filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.6));
  }
  100% {
    filter: drop-shadow(0 0 2px rgba(255, 255, 255, 0.2));
  }
}

.graph-svg circle.node.breathing {
  animation: nodeBreathe 3s infinite ease-in-out;
}

@keyframes particleFlow {
  0% {
    stroke-dashoffset: 20;
    opacity: 0;
  }
  20% {
    opacity: 1;
  }
  80% {
    opacity: 1;
  }
  100% {
    stroke-dashoffset: 0;
    opacity: 0;
  }
}

.particle {
  stroke: #ffffff;
  stroke-width: 2;
  stroke-dasharray: 2 18;
  animation: particleFlow 1s linear infinite;
  pointer-events: none;
}

.link-highlighted {
  stroke: #ffffff !important;
  stroke-width: 2px !important;
  opacity: 0.8 !important;
}

.node-highlighted {
  stroke: #ffffff !important;
  stroke-width: 3px !important;
  filter: drop-shadow(0 0 10px rgba(255, 255, 255, 0.8)) !important;
  opacity: 1 !important;
}

.node-dimmed {
  opacity: 0.15 !important;
}

.link-dimmed {
  opacity: 0.05 !important;
}

/* Entity Types Legend - Bottom Left */
.graph-legend {
  position: absolute;
  bottom: 24px;
  left: 24px;
  background: rgba(255, 255, 255, 0.95);
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid var(--border-color);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  z-index: 10;
}

.legend-title {
  display: block;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.legend-items {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 16px;
  max-width: 320px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-label {
  white-space: nowrap;
}

/* Edge Labels Toggle - Top Right */
.edge-labels-toggle {
  position: absolute;
  top: 60px;
  right: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  background-color: var(--bg-primary);
  padding: 8px 14px;
  border-radius: 20px;
  border: 1px solid var(--border-color);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  z-index: 10;
}

.toggle-switch {
  position: relative;
  display: inline-block;
  width: 40px;
  height: 22px;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--bg-tertiary);
  border-radius: 22px;
  transition: 0.3s;
}

.slider:before {
  position: absolute;
  content: '';
  height: 16px;
  width: 16px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  border-radius: 50%;
  transition: 0.3s;
}

input:checked + .slider {
  background-color: var(--text-secondary);
}

input:checked + .slider:before {
  transform: translateX(18px);
}

.toggle-label {
  font-size: 12px;
  color: var(--text-secondary);
}

/* Detail Panel - Right Side */
.detail-panel {
  position: absolute;
  top: 60px;
  right: 20px;
  width: 320px;
  max-height: calc(100% - 100px);
  background-color: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 13px;
  z-index: 20;
  display: flex;
  flex-direction: column;
}

.detail-panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background-color: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
}

.detail-title {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 14px;
}

.detail-type-badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
  margin-left: auto;
  margin-right: 12px;
}

.detail-close {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  color: var(--text-muted);
  line-height: 1;
  padding: 0;
  transition: color 0.2s;
}

.detail-close:hover {
  color: var(--text-primary);
}

.detail-content {
  padding: 16px;
  overflow-y: auto;
  flex: 1;
}

.detail-row {
  margin-bottom: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.detail-label {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
  min-width: 80px;
}

.detail-value {
  color: var(--text-primary);
  flex: 1;
  word-break: break-word;
}

.detail-value.uuid-text {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: var(--text-secondary);
}

.detail-value.fact-text {
  line-height: 1.5;
  color: var(--text-primary);
}

.detail-section {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid #f0f0f0;
}

.section-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 10px;
}

.properties-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.property-item {
  display: flex;
  gap: 8px;
}

.property-key {
  color: var(--text-muted);
  font-weight: 500;
  min-width: 90px;
}

.property-value {
  color: var(--text-primary);
  flex: 1;
}

.summary-text {
  line-height: 1.6;
  color: var(--text-primary);
  font-size: 12px;
}

.labels-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.label-tag {
  display: inline-block;
  padding: 4px 12px;
  background-color: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  font-size: 11px;
  color: var(--text-secondary);
}

.episodes-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.episode-tag {
  display: inline-block;
  padding: 6px 10px;
  background: #f8f8f8;
  border: 1px solid #e8e8e8;
  border-radius: 6px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: var(--text-secondary);
  word-break: break-all;
}

/* Edge relation header */
.edge-relation-header {
  background: #f8f8f8;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.5;
  word-break: break-word;
}

/* Building hint */
.graph-building-hint {
  position: absolute;
  bottom: 160px; /* Moved up from 80px */
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.65);
  backdrop-filter: blur(8px);
  color: var(--text-primary);
  padding: 10px 20px;
  border-radius: 30px;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.1);
  font-weight: 500;
  letter-spacing: 0.5px;
  z-index: 100;
}

.memory-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  animation: breathe 2s ease-in-out infinite;
}

.memory-icon {
  width: 18px;
  height: 18px;
  color: var(--text-secondary);
}

@keyframes breathe {
  0%,
  100% {
    opacity: 0.7;
    transform: scale(1);
    filter: drop-shadow(0 0 2px rgba(76, 175, 80, 0.3));
  }
  50% {
    opacity: 1;
    transform: scale(1.15);
    filter: drop-shadow(0 0 8px rgba(76, 175, 80, 0.6));
  }
}

/* Prompt style after simulation ends */
.graph-building-hint.finished-hint {
  background: rgba(0, 0, 0, 0.65);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.finished-hint .hint-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
}

.finished-hint .hint-icon {
  width: 18px;
  height: 18px;
  color: var(--text-primary);
}

.finished-hint .hint-text {
  flex: 1;
  white-space: nowrap;
}

.hint-close-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  color: var(--text-primary);
  transition: all 0.2s;
  margin-left: 8px;
  flex-shrink: 0;
}

.hint-close-btn:hover {
  background: rgba(255, 255, 255, 0.35);
  transform: scale(1.1);
}

/* Loading spinner */
.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #eeeeee;
  border-top-color: var(--text-secondary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

/* Self-loop styles */
.self-loop-header {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #f0f0f0 0%, #f5f5f5 100%);
  border: 1px solid var(--border-color);
}

.self-loop-count {
  margin-left: auto;
  font-size: 11px;
  color: var(--text-secondary);
  background: rgba(255, 255, 255, 0.8);
  padding: 2px 8px;
  border-radius: 10px;
}

.self-loop-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.self-loop-item {
  background-color: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
}

.self-loop-item-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background-color: var(--bg-tertiary);
  cursor: pointer;
  transition: background 0.2s;
}

.self-loop-item-header:hover {
  background-color: var(--bg-tertiary);
}

.self-loop-item.expanded .self-loop-item-header {
  background: #e8e8e8;
}

.self-loop-index {
  font-size: 10px;
  font-weight: 600;
  color: var(--text-muted);
  background-color: var(--bg-tertiary);
  padding: 2px 6px;
  border-radius: 4px;
}

.self-loop-name {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-primary);
  flex: 1;
}

.self-loop-toggle {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-muted);
  background-color: var(--bg-tertiary);
  border-radius: 4px;
  transition: all 0.2s;
}

.self-loop-item.expanded .self-loop-toggle {
  background: #d0d0d0;
  color: var(--text-secondary);
}

.self-loop-item-content {
  padding: 12px;
  border-top: 1px solid var(--border-color);
}

.self-loop-item-content .detail-row {
  margin-bottom: 8px;
}

.self-loop-item-content .detail-label {
  font-size: 11px;
  min-width: 60px;
}

.self-loop-item-content .detail-value {
  font-size: 12px;
}

.self-loop-episodes {
  margin-top: 8px;
}

.episodes-list.compact {
  flex-direction: row;
  flex-wrap: wrap;
  gap: 4px;
}

.episode-tag.small {
  padding: 3px 6px;
  font-size: 9px;
}

.skeleton-loader {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.skeleton-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid var(--border-color);
  animation: pulse-ring 2s infinite cubic-bezier(0.2, 0.8, 0.2, 1);
  opacity: 0;
}

.ring-1 {
  width: 100px;
  height: 100px;
  animation-delay: 0s;
}
.ring-2 {
  width: 150px;
  height: 150px;
  animation-delay: 0.3s;
}
.ring-3 {
  width: 200px;
  height: 200px;
  animation-delay: 0.6s;
}

.skeleton-text {
  margin-top: 120px;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-muted);
  letter-spacing: 2px;
  animation: pulse-text 1.5s infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  50% {
    opacity: 0.5;
  }
  100% {
    transform: scale(1.5);
    opacity: 0;
  }
}

@keyframes pulse-text {
  0%,
  100% {
    opacity: 0.3;
  }
  50% {
    opacity: 1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton-ring,
  .skeleton-text {
    animation: none;
    opacity: 0.5;
  }
}
</style>
