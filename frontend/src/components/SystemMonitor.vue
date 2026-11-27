<template>
  <div class="system-monitor-overlay" :class="{ visible: show }">
    <div class="monitor-panel" aria-label="System Metrics Monitor">
      <div class="monitor-header">
        <span class="blinking-dot"></span> SYSTEM OVERRIDE
      </div>
      <div class="monitor-metrics">
        <div class="metric-group" aria-hidden="true">
          <label>CPU</label>
          <div class="bar">
            <div class="fill" :style="{ width: cpu + '%' }"></div>
          </div>
          <span>{{ cpu }}%</span>
        </div>
        <div class="metric-group" aria-hidden="true">
          <label>MEM</label>
          <div class="bar">
            <div class="fill" :style="{ width: mem + '%' }"></div>
          </div>
          <span>{{ mem }}%</span>
        </div>
        <div class="metric-group" aria-hidden="true">
          <label>NET</label>
          <span class="net-value">{{ net }} MB/s</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import socket from '@/api/socket';

const show = ref(true);
const cpu = ref(0);
const mem = ref(0);
const net = ref(0.0);

onMounted(() => {
  socket.on('system_metrics', (data) => {
    if (data.cpu_percent !== undefined) {
      cpu.value = Math.round(data.cpu_percent);
    }
    if (data.memory_percent !== undefined) {
      mem.value = Math.round(data.memory_percent);
    }
    if (
      data.network_recv_kbps !== undefined &&
      data.network_sent_kbps !== undefined
    ) {
      const totalNetMbps =
        (data.network_recv_kbps + data.network_sent_kbps) / 1024;
      net.value = totalNetMbps.toFixed(1);
    }
  });
});

onUnmounted(() => {
  socket.off('system_metrics');
});
</script>

<style scoped>
.system-monitor-overlay {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 9999;
  font-family: var(--font-mono);
  font-size: 10px;
  pointer-events: none;
  opacity: 0.8;
  transition: opacity 0.3s;
}

.monitor-panel {
  background: rgba(10, 10, 12, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.4);
  padding: 12px;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
  color: var(--text-primary);
  border-radius: 4px;
}

.monitor-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  font-weight: bold;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--text-primary);
  text-shadow: none;
}

.blinking-dot {
  width: 6px;
  height: 6px;
  background-color: var(--bg-primary);
  border-radius: 50%;
  animation: pulse 1.5s infinite;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
}

.monitor-metrics {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.metric-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-group label {
  width: 25px;
  color: #8892b0;
  font-weight: 600;
}

.bar {
  flex: 1;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  min-width: 60px;
  border-radius: 2px;
  overflow: hidden;
}

.fill {
  height: 100%;
  background-color: var(--bg-primary);
  transition: width 1s ease-out;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
}

.net-value {
  width: 60px;
  text-align: right;
}

@keyframes pulse {
  0% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
  100% {
    opacity: 1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .blinking-dot {
    animation: none;
  }
  .fill {
    transition: none;
  }
}
</style>
