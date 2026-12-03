<template>
  <div class="home-container">
    <NetworkBackground />
    <!-- top navigation bar -->
    <nav class="navbar">
      <div class="nav-brand"><GlitchText text="HIVEMIND PREDICTOR" /></div>
      <div class="nav-links">
        <a
          href="https://github.com/PelleNybe/Hivemind-Predictor"
          target="_blank"
          rel="noopener noreferrer"
          class="github-link"
        >
          GitHub Repository <span class="arrow">↗</span>
        </a>
      </div>
    </nav>
    <div class="main-content">
      <!-- Upper part:Hero area -->
      <section class="hero-section">
        <div class="hero-left">
          <div class="tag-row">
            <span class="gray-tag">Universal swarm intelligence engine</span>
            <span class="version-text">/ v1.0 Production Build</span>
          </div>
          <h1 class="main-title">
            Initialize parallel realities<br />
            <span class="gradient-text"
              ><TypingText
                text="Predict the outcome of any scenario"
                :speed="100"
                :delay="500"
            /></span>
          </h1>
          <div class="hero-desc">
            <p>
              Using precise foundational data,
              <span class="highlight-bold">HiveMind Predictor</span> synthesizes
              thousands of unique behavioral entities to generate corresponding
              reality seeds.
              <span class="highlight-gray">Massive-scale Agents</span> interact
              within an autonomous parallel universe. Inject variables from a
              global perspective to discover the
              <span class="highlight-code">"optimal strategic vector"</span> in
              dynamic, complex group environments.
            </p>
            <p class="hero-subtext">
              Rehearse tomorrow. Secure decisive advantages after rigorous
              simulations.
            </p>
          </div>
          <h2 class="section-title">SYSTEM READY</h2>
          <p class="section-desc">
            The inference engine is currently on standby and can ingest multiple
            instances of unstructured data to compute the simulation sequence.
          </p>
          <div class="intro-image-container">
            <img
              src="../assets/hivemindpredictorintro.webp"
              alt="HiveMind Predictor Intro"
              class="intro-image"
            />
          </div>
          <!-- Data indicator card -->
          <div class="metrics-row">
            <div class="metric-card">
              <div class="metric-value">Low Cost</div>
              <div class="metric-label">
                Average regular simulation cost is $5/run
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-value">High Availability</div>
              <div class="metric-label">
                Supports up to one million agent simulations
              </div>
            </div>
          </div>
          <!-- Introduction to project simulation steps (Add new area) -->
          <div class="steps-container">
            <div class="steps-header">
              <span class="diamond-icon">◇</span> Workflow Sequence
            </div>
            <div class="workflow-list">
              <img
                src="../assets/hivemindpredictorstages.webp"
                alt="HiveMind Predictor Stages"
                class="stages-image"
              />
            </div>
          </div>
        </div>
        <!-- Right column: Interactive console -->
        <div class="right-panel">
          <div class="console-box">
            <!-- Upload area -->
            <div class="console-section">
              <div class="console-header">
                <label for="reality-seeds-upload" class="console-label"
                  >01 / Reality Seeds</label
                >
                <span class="console-meta"
                  >Supported formats: PDF, MD, TXT</span
                >
              </div>
              <div
                class="upload-zone"
                tabindex="0"
                role="button"
                aria-label="Upload reality seeds files"
                @keydown.enter.prevent="triggerFileInput"
                @keydown.space.prevent="triggerFileInput"
                :class="{
                  'drag-over': isDragOver,
                  'has-files': files.length > 0,
                }"
                @dragover.prevent="handleDragOver"
                @dragleave.prevent="handleDragLeave"
                @drop.prevent="handleDrop"
                @click="triggerFileInput"
              >
                <input
                  aria-label="Simulation Topic"
                  id="reality-seeds-upload"
                  ref="fileInput"
                  type="file"
                  multiple
                  accept=".pdf,.md,.txt"
                  @change="handleFileSelect"
                  style="display: none"
                  :disabled="loading"
                />
                <div v-if="files.length === 0" class="upload-state">
                  <div class="upload-icon">↑</div>
                  <div class="upload-title">Drag and drop reality seeds</div>
                  <div class="upload-hint">
                    Or click to browse the local file system
                  </div>
                </div>
                <div v-else class="file-list">
                  <div
                    v-for="(file, index) in files"
                    :key="index"
                    class="file-item"
                  >
                    <span class="file-icon">📄</span>
                    <span class="file-name">{{ file.name }}</span>
                    <button
                      @click.stop="removeFile(index)"
                      aria-label="Remove file"
                      class="remove-btn"
                    >
                      ×
                    </button>
                  </div>
                </div>
              </div>
            </div>
            <!-- dividing line -->
            <div class="console-divider">
              <span>input parameters</span>
            </div>
            <!-- input area -->
            <div class="console-section">
              <div class="console-header">
                <label for="simulation-prompt" class="console-label"
                  >>_ 02 / Simulation Prompt</label
                >
              </div>
              <div class="input-wrapper">
                <textarea
                  aria-label="Simulation Details"
                  id="simulation-prompt"
                  v-model="formData.simulationRequirement"
                  class="code-input"
                  placeholder="// Define simulation scenario..."
                  rows="6"
                  :disabled="loading"
                ></textarea>
                <div class="model-badge">engine: HiveMind Predictor-V1.0</div>
              </div>
            </div>
            <!-- start button -->
            <div class="console-section btn-section">
              <button
                class="start-engine-btn"
                aria-label="Start the Engine"
                @click="startSimulation"
                :disabled="!canSubmit || loading"
                :aria-busy="loading"
                :aria-disabled="!canSubmit"
                style="margin-bottom: 12px"
              >
                <span v-if="!loading">Start the Engine</span>
                <span v-else>Initializing...</span>
                <span class="btn-arrow">→</span>
              </button>
              <button
                class="start-engine-btn secondary"
                @click="triggerConfigUpload"
                style="
                  background: rgba(255, 255, 255, 0.5);
                  color: black;
                  border: 1px solid #ccc;
                "
              >
                <span>Import Scenario (.json)</span>
                <span class="btn-arrow">→</span>
              </button>
              <input
                aria-label="Search"
                type="file"
                ref="configInput"
                style="display: none"
                accept=".json"
                @change="handleConfigImport"
              />
            </div>
          </div>
        </div>
      </section>
      <!-- Historical project database -->
      <ScenarioTemplates @select-template="handleTemplateSelection" />
      <HistoryDatabase />
      <footer class="branding-footer">
        <span class="branding-text">
          Built by
          <a
            href="https://github.com/PelleNybe"
            target="_blank"
            rel="noopener noreferrer"
            class="branding-link"
            >Pelle</a
          >
          at
          <a
            href="https://coraxcolab.com"
            target="_blank"
            rel="noopener noreferrer"
            class="branding-link"
            >Corax CoLAB</a
          >
          <span class="branding-sep">·</span>
          <a
            href="https://buymeacoffee.com/pellenybe"
            target="_blank"
            rel="noopener noreferrer"
            class="branding-link"
            >Sponsor</a
          >
          <span class="branding-sep">·</span>
          <span>AGPL-3.0</span>
        </span>
      </footer>
    </div>
  </div>
</template>
<script setup>
/* eslint-disable no-unused-vars */
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import ScenarioTemplates from '../components/ScenarioTemplates.vue';
import HistoryDatabase from '../components/HistoryDatabase.vue';
import NetworkBackground from '../components/NetworkBackground.vue';
import GlitchText from '../components/GlitchText.vue';
import TypingText from '../components/TypingText.vue';
const router = useRouter();
// form data
const formData = ref({
  simulationRequirement: '',
});
// file list
const files = ref([]);

const animatedEntities = ref(0);
const animatedLatency = ref(150);
const animatedPrecision = ref(0);

onMounted(() => {
  // Animate metrics
  const duration = 2000; // ms
  const frames = 60;
  let frame = 0;

  const timer = setInterval(() => {
    frame++;
    const progress = frame / frames;
    // ease out quad
    const ease = 1 - (1 - progress) * (1 - progress);

    animatedEntities.value = Math.floor(ease * 25000);
    animatedLatency.value = Math.floor(150 - ease * 100); // 150 down to 50
    animatedPrecision.value = ease * 99.8;

    if (frame >= frames) {
      clearInterval(timer);
      animatedEntities.value = 25000;
      animatedLatency.value = 50;
      animatedPrecision.value = 99.8;
    }
  }, duration / frames);
});
// state
const loading = ref(false);
const error = ref('');
const isDragOver = ref(false);
// File input reference
const fileInput = ref(null);
// Computed properties:Is it possible to submit
const canSubmit = computed(() => {
  return (
    formData.value.simulationRequirement.trim() !== '' && files.value.length > 0
  );
});
// Trigger file selection
const triggerFileInput = () => {
  if (!loading.value) {
    fileInput.value?.click();
  }
};
// Handle file selection
const handleTemplateSelection = (template) => {
  formData.value.simulationRequirement = template.prompt;
  const file = new File([template.fileContent], template.fileName, {
    type: 'text/plain',
  });
  files.value = [file];
};
const handleFileSelect = (event) => {
  const selectedFiles = Array.from(event.target.files);
  addFiles(selectedFiles);
};
// Handling drag and drop related
const handleDragOver = (e) => {
  if (!loading.value) {
    isDragOver.value = true;
  }
};
const handleDragLeave = (e) => {
  isDragOver.value = false;
};
const handleDrop = (e) => {
  isDragOver.value = false;
  if (loading.value) return;
  const droppedFiles = Array.from(e.dataTransfer.files);
  addFiles(droppedFiles);
};
// Add files
const addFiles = (newFiles) => {
  const validFiles = newFiles.filter((file) => {
    const ext = file.name.split('.').pop().toLowerCase();
    return ['pdf', 'md', 'txt'].includes(ext);
  });
  files.value.push(...validFiles);
};
// Remove files
const removeFile = (index) => {
  files.value.splice(index, 1);
};
// scroll to bottom
const scrollToBottom = () => {
  window.scrollTo({
    top: document.body.scrollHeight,
    behavior: 'smooth',
  });
};
// Live Multi-Agent Simulation - Jump now,APICalled atProcesspage progress
const startSimulation = () => {
  if (!canSubmit.value || loading.value) return;
  // Store data to be uploaded
  import('../store/pendingUpload.js').then(({ setPendingUpload }) => {
    setPendingUpload(files.value, formData.value.simulationRequirement);
    // Transition to processing stage (use special identifier to indicate new project)
    router.push({
      name: 'Process',
      params: { projectId: 'new' },
    });
  });
};
</script>
<style scoped>
/* Global variables and reset */
:root {
  --black: #000000;
  --white: #ffffff;
  --gray-dark: #333333;
  --gray-light: #f5f5f5;
  --gray-text: #666666;
  --border: #e5e5e5;
  /* 
    use Space Grotesk As the main title font,JetBrains Mono as code/label font
    Make sure you are index.html introduce these Google Fonts
  */
  --font-mono: 'JetBrains Mono', monospace;
  --font-sans: 'Space Grotesk', 'Space Grotesk', system-ui, sans-serif;
  --font-cn: 'Space Grotesk', system-ui, sans-serif;
}
.home-container {
  min-height: 100vh;
  background: rgba(255, 255, 255, 0.5);
  font-family: var(--font-sans);
  color: var(--text-primary);
}
/* top navigation */
.navbar {
  height: 60px;
  background: linear-gradient(
    135deg,
    var(--accent-magenta) 0%,
    var(--accent-cyan) 100%
  );
  color: var(--text-primary);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40px;
}
.nav-brand {
  font-family: var(--font-mono);
  font-weight: 800;
  letter-spacing: 1px;
  font-size: 1.2rem;
}
.nav-links {
  display: flex;
  align-items: center;
}
.github-link {
  color: var(--text-primary);
  text-decoration: none;
  font-family: var(--font-mono);
  font-size: 0.9rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: opacity 0.2s;
}
.github-link:hover {
  opacity: 0.8;
}
.arrow {
  font-family: sans-serif;
}
/* Main content area */
.main-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 60px 40px;
}
/* Hero area */
.hero-section {
  display: flex;
  justify-content: space-between;
  margin-bottom: 80px;
  position: relative;
}
.hero-left {
  flex: 1;
  padding-right: 60px;
}
.tag-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 25px;
  font-family: var(--font-mono);
  font-size: 0.8rem;
}
.gray-tag {
  background-color: var(--accent-cyan);
  color: var(--text-primary);
  padding: 4px 10px;
  font-weight: 700;
  letter-spacing: 1px;
  font-size: 0.75rem;
}
.version-text {
  color: var(--text-muted);
  font-weight: 500;
  letter-spacing: 0.5px;
}
.main-title {
  font-size: 4.5rem;
  line-height: 1.2;
  font-weight: 500;
  margin: 0 0 40px 0;
  letter-spacing: -2px;
  color: var(--text-primary);
}
.gradient-text {
  background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  display: inline-block;
}
.hero-desc {
  font-size: 1.05rem;
  line-height: 1.8;
  color: var(--text-secondary);
  max-width: 640px;
  margin-bottom: 50px;
  font-weight: 400;
  text-align: justify;
}
.hero-desc p {
  margin-bottom: 1.5rem;
}
.highlight-bold {
  color: var(--text-primary);
  font-weight: 700;
}
.highlight-gray {
  color: var(--accent-cyan);
  font-weight: 700;
  font-family: var(--font-mono);
}
.highlight-code {
  background: rgba(0, 0, 0, 0.05);
  padding: 2px 6px;
  border-radius: 2px;
  font-family: var(--font-mono);
  font-size: 0.9em;
  color: var(--text-primary);
  font-weight: 600;
}
.slogan-text {
  font-size: 1.2rem;
  font-weight: 520;
  color: var(--text-primary);
  letter-spacing: 1px;
  border-left: 3px solid #8b5cf6;
  padding-left: 15px;
  margin-top: 20px;
}
.blinking-cursor {
  color: var(--accent-cyan);
  animation: blink 1s step-end infinite;
  font-weight: 700;
}
@keyframes blink {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0;
  }
}
.decoration-square {
  width: 16px;
  height: 16px;
  background-color: var(--accent-cyan);
}
.hero-right {
  flex: 0.8;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: flex-end;
}
.logo-container {
  width: 100%;
  display: flex;
  justify-content: flex-end;
  padding-right: 40px;
}
.hero-logo {
  max-width: 400px; /* Adjustmentlogosize */
  width: 100%;
}
.scroll-down-btn {
  width: 40px;
  height: 40px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--accent-cyan);
  font-size: 1.2rem;
  transition: all 0.2s;
}
.scroll-down-btn:hover {
  border-color: var(--accent-cyan);
}
/* Dashboard Two column layout */
.dashboard-section {
  display: flex;
  gap: 60px;
  border-top: 1px solid var(--border);
  padding-top: 60px;
  align-items: flex-start;
}
.dashboard-section .left-panel,
.dashboard-section .right-panel {
  display: flex;
  flex-direction: column;
}
/* left panel */
.left-panel {
  flex: 0.8;
}
.panel-header {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}
.status-dot {
  color: var(--accent-cyan);
  font-size: 0.8rem;
}
.section-title {
  font-size: 2rem;
  background: linear-gradient(
    90deg,
    var(--accent-magenta) 0%,
    var(--accent-cyan) 100%
  );
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  display: inline-block;
  font-weight: 520;
  margin: 0 0 15px 0;
}
.section-desc {
  color: var(--text-secondary);
  margin-bottom: 25px;
  line-height: 1.6;
}
.intro-image-container {
  margin-bottom: 30px;
  width: 100%;
}
.intro-image {
  width: 100%;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
}
.stages-image {
  width: 100%;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
}
.metrics-row {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
}
.metric-card {
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  padding: 20px 30px;
  min-width: 150px;
}
.metric-value {
  font-family: var(--font-mono);
  color: var(--accent-magenta);
  font-size: 1.8rem;
  font-weight: 520;
  margin-bottom: 5px;
}
.metric-label {
  font-size: 0.85rem;
  color: var(--text-muted);
}
/* Introduction to project simulation steps */
.steps-container {
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  padding: 30px;
  position: relative;
}
.steps-header {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-bottom: 25px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.diamond-icon {
  font-size: 1.2rem;
  line-height: 1;
}
.workflow-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.workflow-item {
  display: flex;
  align-items: flex-start;
  gap: 20px;
}
.step-num {
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--text-primary);
  opacity: 0.3;
}
.step-info {
  flex: 1;
}
.step-title {
  font-weight: 520;
  font-size: 1rem;
  margin-bottom: 4px;
}
.step-desc {
  font-size: 0.85rem;
  color: var(--text-secondary);
}
/* Right interactive console */
.right-panel {
  flex: 1.2;
}
.console-box {
  border: 1px solid var(--border-color); /* outer solid line */
  padding: 8px; /* Padding creates a double border feel */
}
.console-section {
  padding: 20px;
}
.console-section.btn-section {
  padding-top: 0;
}
.console-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-secondary);
}
.upload-zone {
  border: 2px dashed #a78bfa;
  height: 200px;
  overflow-y: auto;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  background: rgba(255, 255, 255, 0.5);
}
.upload-zone.has-files {
  align-items: flex-start;
}
.upload-zone:hover {
  background: rgba(255, 255, 255, 0.8);
  border-color: var(--text-muted);
}
.upload-zone:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: -2px;
}
.upload-state {
  text-align: center;
}
.upload-icon {
  width: 40px;
  height: 40px;
  border: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 15px;
  color: var(--text-muted);
}
.upload-title {
  font-weight: 500;
  font-size: 0.9rem;
  margin-bottom: 5px;
}
.upload-hint {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-muted);
}
.file-list {
  width: 100%;
  padding: 15px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.file-item {
  display: flex;
  align-items: center;
  background: rgba(255, 255, 255, 0.5);
  padding: 8px 12px;
  border: 1px solid rgba(139, 92, 246, 0.3);
  background: rgba(255, 255, 255, 0.7);
  border-radius: 8px;
  font-family: var(--font-mono);
  font-size: 0.85rem;
}
.file-name {
  flex: 1;
  margin: 0 10px;
}
.remove-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.2rem;
  color: var(--text-muted);
}
.console-divider {
  display: flex;
  align-items: center;
  margin: 10px 0;
}
.console-divider::before,
.console-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: #eee;
}
.console-divider span {
  padding: 0 15px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-muted);
  letter-spacing: 1px;
}
.input-wrapper {
  position: relative;
  border: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.5);
}
.code-input {
  width: 100%;
  border: none;
  background: rgba(255, 255, 255, 0.5);
  padding: 20px;
  font-family: var(--font-mono);
  font-size: 0.9rem;
  line-height: 1.6;
  resize: vertical;
  outline: none;
  min-height: 150px;
}
.model-badge {
  position: absolute;
  bottom: 10px;
  right: 15px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-muted);
}
.start-engine-btn {
  width: 100%;
  background: linear-gradient(
    135deg,
    var(--accent-magenta) 0%,
    var(--accent-cyan) 100%
  );
  color: var(--text-primary);
  border: none;
  padding: 20px;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 1.1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 8px;
  letter-spacing: 1px;
  position: relative;
  overflow: hidden;
}
/* Clickable state (not disabled) */
.start-engine-btn:not(:disabled) {
  background: linear-gradient(
    135deg,
    var(--accent-magenta) 0%,
    var(--accent-cyan) 100%
  );
  border: none;
  animation: pulse-border 2s infinite;
}
.start-engine-btn:hover:not(:disabled) {
  background-color: var(--accent-cyan);
  border-color: var(--accent-cyan);
  transform: translateY(-2px);
}
.start-engine-btn:active:not(:disabled) {
  transform: translateY(0);
}
.start-engine-btn:disabled {
  background-color: var(--border-color);
  color: var(--text-muted);
  cursor: not-allowed;
  transform: none;
  border: 1px solid #e5e5e5;
}
.start-engine-btn:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}
/* Boot animation: subtle border pulse */
@keyframes pulse-border {
  0% {
    box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.4);
  }
  70% {
    box-shadow: 0 0 0 10px rgba(244, 63, 94, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(0, 0, 0, 0);
  }
}
/* Responsive adaptation */
@media (max-width: 1024px) {
  .dashboard-section {
    flex-direction: column;
  }
  .hero-section {
    flex-direction: column;
    text-align: center;
  }
  .hero-left {
    padding-right: 0;
    margin-bottom: 40px;
  }
  .hero-logo {
    max-width: 200px;
    margin-bottom: 20px;
  }
}
</style>
<style scoped>
/* Cool entrance animations for Home components */
.main-title {
  animation: slide-up 0.8s ease-out forwards;
  opacity: 0;
  transform: translateY(20px);
}
.hero-desc {
  animation: slide-up 0.8s ease-out 0.4s forwards;
  opacity: 0;
  transform: translateY(20px);
}
.dashboard-section {
  animation: fade-in 1s ease-out 0.8s forwards;
  opacity: 0;
}
@keyframes slide-up {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
@keyframes fade-in {
  to {
    opacity: 1;
  }
}
/* Enhancing Start button with hover glitch effect */
.start-engine-btn:not(:disabled) {
  overflow: hidden;
  position: relative;
  z-index: 1;
}
.start-engine-btn:not(:disabled)::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transition: all 0.5s ease;
  z-index: -1;
}
.start-engine-btn:not(:disabled):hover::before {
  left: 100%;
}
.start-engine-btn:not(:disabled):hover {
  animation: button-glitch 0.2s cubic-bezier(0.25, 0.46, 0.45, 0.94) both
    infinite;
  background: linear-gradient(
    135deg,
    #f43f5e 0%,
    #fb923c 100%
  ); /* Maintain black on hover, glitch does the work */
}
@keyframes button-glitch {
  0% {
    transform: translate(0);
  }
  20% {
    transform: translate(-2px, 2px);
  }
  40% {
    transform: translate(-2px, -2px);
  }
  60% {
    transform: translate(2px, 2px);
  }
  80% {
    transform: translate(2px, -2px);
  }
  100% {
    transform: translate(0);
  }
}
/* Enhanced Drag and Drop zone */
.upload-zone {
  position: relative;
}
.upload-zone::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border: 2px dashed #999;
  opacity: 0;
  transition:
    opacity 0.3s,
    transform 0.3s;
  pointer-events: none;
}
.upload-zone.drag-over::after {
  opacity: 1;
  transform: scale(0.98);
  animation: border-dash 1s linear infinite;
}
@keyframes border-dash {
  to {
    stroke-dashoffset: -20;
  }
}
/* Subtle attribution footer */
.branding-footer {
  margin-top: 48px;
  padding: 20px 0 12px;
  border-top: 1px solid var(--border-color, rgba(128, 128, 128, 0.2));
  text-align: center;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-muted, #888);
  opacity: 0.75;
  transition: opacity 0.2s ease;
}
.branding-footer:hover {
  opacity: 1;
}
.branding-link {
  color: var(--text-primary, inherit);
  text-decoration: none;
  border-bottom: 1px solid transparent;
  transition: border-color 0.2s ease;
}
.branding-link:hover {
  border-bottom-color: currentColor;
}
.branding-sep {
  margin: 0 8px;
  opacity: 0.5;
}
</style>
