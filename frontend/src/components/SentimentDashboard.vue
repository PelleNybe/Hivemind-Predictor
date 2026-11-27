<template>
  <div class="sentiment-dashboard">
    <div class="header">
      <span class="diamond-icon">◇</span>
      <span class="title">Real-time Sentiment</span>
      <span class="score-badge" :class="sentimentClass">{{ avgScore }}</span>
    </div>
    <div class="chart-container" ref="chartRef">
      <!-- D3.js chart will be rendered here -->
    </div>
    <div class="factions-container" v-if="factions.length > 0">
      <div
        class="header"
        style="
          margin-top: 15px;
          border-top: 1px dashed var(--border-color);
          padding-top: 15px;
        "
      >
        <span class="diamond-icon">◈</span>
        <span class="title">Emerging Factions (Strongest Bonds)</span>
      </div>
      <div class="faction-list">
        <div v-for="(faction, idx) in factions" :key="idx" class="faction-item">
          <span class="faction-agents"
            >@{{ faction.agent1 }} & @{{ faction.agent2 }}</span
          >
          <span class="faction-strength">Strength: {{ faction.strength }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed, onBeforeUnmount } from 'vue';
import * as d3 from 'd3';

const props = defineProps({
  simulationId: {
    type: String,
    default: null,
  },
  sentiments: {
    type: Array,
    default: () => [],
  },
});

const chartRef = ref(null);
const factions = ref([]);
let factionsTimer = null;
let svg = null;
let x, y, xAxis, yAxis, line, area;
let width = 300;
let height = 120;
const margin = { top: 10, right: 10, bottom: 20, left: 30 };

const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;

// Simple moving average calculation
const smoothData = (data, windowSize = 5) => {
  let sum = 0;
  const result = [];
  for (let i = 0, len = data.length; i < len; i++) {
    const val = data[i];
    sum += val.score;
    if (i >= windowSize) {
      sum -= data[i - windowSize].score;
    }
    const count = Math.min(i + 1, windowSize);
    result.push({ ...val, smoothedScore: sum / count, index: i });
  }
  return result;
};

const processedData = computed(() => {
  return smoothData(props.sentiments);
});

const avgScore = computed(() => {
  if (props.sentiments.length === 0) return 'Neutral';
  const len = props.sentiments.length;
  let sum = 0;
  // ⚡ Optimization: Replaced O(N) filter and reduce with O(1) loop for recent items
  const start = Math.max(0, len - 10);
  for (let i = start; i < len; i++) {
    sum += props.sentiments[i].score;
  }
  if (sum > 2) return 'Positive';
  if (sum < -2) return 'Negative';
  return 'Neutral';
});

const sentimentClass = computed(() => {
  return avgScore.value.toLowerCase();
});

const fetchFactions = async () => {
  if (!props.simulationId) return;
  try {
    const res = await fetch(`/api/simulation/${props.simulationId}/factions`);
    const data = await res.json();
    if (data.success && data.factions) {
      factions.value = data.factions;
    }
  } catch (err) {
    console.error('Failed to fetch factions:', err);
  }
};

const initChart = () => {
  if (!chartRef.value) return;

  // Clear any existing svg
  d3.select(chartRef.value).selectAll('*').remove();

  width = chartRef.value.clientWidth || 300;

  svg = d3
    .select(chartRef.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .append('g')
    .attr('transform', `translate(${margin.left},${margin.top})`);

  x = d3.scaleLinear().range([0, innerWidth]);
  y = d3.scaleLinear().domain([-1.5, 1.5]).range([innerHeight, 0]);

  xAxis = svg
    .append('g')
    .attr('transform', `translate(0,${innerHeight})`)
    .attr('class', 'axis-x');

  yAxis = svg.append('g').attr('class', 'axis-y');

  // Add a zero line
  svg
    .append('line')
    .attr('x1', 0)
    .attr('x2', innerWidth)
    .attr('y1', y(0))
    .attr('y2', y(0))
    .attr('stroke', '#ccc')
    .attr('stroke-dasharray', '4,4');

  line = d3
    .line()
    .x((d) => x(d.index))
    .y((d) => y(d.smoothedScore))
    .curve(d3.curveMonotoneX);

  area = d3
    .area()
    .x((d) => x(d.index))
    .y0(y(0))
    .y1((d) => y(d.smoothedScore))
    .curve(d3.curveMonotoneX);

  svg
    .append('path')
    .attr('class', 'line-path')
    .attr('fill', 'none')
    .attr('stroke', 'var(--black)')
    .attr('stroke-width', 2);

  svg
    .append('path')
    .attr('class', 'area-path')
    .attr('fill', 'rgba(0, 0, 0, 0.1)');
};

const updateChart = () => {
  if (!svg || !processedData.value.length) return;

  const data = processedData.value;
  x.domain(d3.extent(data, (d) => d.index));

  xAxis.call(d3.axisBottom(x).ticks(5).tickFormat(''));
  yAxis.call(
    d3
      .axisLeft(y)
      .ticks(3)
      .tickValues([-1, 0, 1])
      .tickFormat((d) => (d > 0 ? '+' : d < 0 ? '-' : '0'))
  );

  svg.select('.line-path').datum(data).attr('d', line);

  svg.select('.area-path').datum(data).attr('d', area);
};

let resizeObserver;

onMounted(() => {
  initChart();
  updateChart();

  // Handle resize
  resizeObserver = new ResizeObserver(() => {
    initChart();
    updateChart();
  });
  if (chartRef.value) {
    resizeObserver.observe(chartRef.value);
  }
});

onBeforeUnmount(() => {
  if (resizeObserver && chartRef.value) {
    resizeObserver.unobserve(chartRef.value);
  }
});

watch(
  () => props.sentiments,
  () => {
    updateChart();
  },
  { deep: true }
);
</script>

<style scoped>
.sentiment-dashboard {
  border: 1px solid var(--border);
  background: var(--white);
  padding: 15px;
  margin-top: 15px;
}

.header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
  font-family: var(--font-mono);
  font-size: 0.85rem;
}

.title {
  font-weight: bold;
}

.score-badge {
  margin-left: auto;
  padding: 2px 8px;
  border-radius: 2px;
  font-weight: bold;
  font-size: 0.75rem;
}

.score-badge.positive {
  background: #e6f4ea;
  color: #137333;
}

.score-badge.negative {
  background: #fce8e6;
  color: #c5221f;
}

.score-badge.neutral {
  background: #f1f3f4;
  color: #5f6368;
}

.chart-container {
  width: 100%;
  height: 120px;
  overflow: hidden;
}

/* Override D3 styles */
:deep(.domain) {
  stroke: var(--border);
}
:deep(.tick line) {
  stroke: var(--border);
}
:deep(.tick text) {
  fill: var(--gray-text);
  font-family: var(--font-mono);
  font-size: 10px;
}
</style>

.factions-container { display: flex; flex-direction: column; gap: 8px; }
.faction-list { display: flex; flex-direction: column; gap: 6px; max-height:
120px; overflow-y: auto; } .faction-item { display: flex; justify-content:
space-between; font-size: 11px; background: var(--bg-primary); padding: 4px 8px;
border: 1px solid var(--border-color); } .faction-agents { color:
var(--text-primary); font-family: var(--font-mono); } .faction-strength { color:
var(--text-secondary); font-style: italic; }
