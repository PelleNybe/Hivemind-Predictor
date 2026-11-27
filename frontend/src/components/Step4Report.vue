<template>
  <!-- eslint-disable vue/no-v-html -->
  <div class="report-panel">
    <!-- Main Split Layout -->
    <div class="main-split-layout">
      <!-- LEFT PANEL: Report Style -->
      <div class="left-panel report-style" ref="leftPanel">
        <div v-if="reportOutline" class="report-content-wrapper">
          <!-- Report Header -->
          <div class="report-header-block">
            <div class="report-meta">
              <span class="report-tag">Prediction Report</span>
              <span class="report-id"
                >ID: {{ reportId || 'REF-2024-X92' }}</span
              >
            </div>
            <h1 class="main-title">{{ reportOutline.title }}</h1>
            <p class="sub-title">{{ reportOutline.summary }}</p>
            <div class="header-divider"></div>
          </div>

          <!-- Sections List -->
          <div class="sections-list">
            <div
              v-for="(section, idx) in reportOutline.sections"
              :key="idx"
              class="report-section-item"
              :class="{
                'is-active': currentSectionIndex === idx + 1,
                'is-completed': isSectionCompleted(idx + 1),
                'is-pending':
                  !isSectionCompleted(idx + 1) &&
                  currentSectionIndex !== idx + 1,
              }"
            >
              <div
                class="section-header-row"
                role="button"
                tabindex="0"
                :aria-expanded="!collapsedSections.has(idx)"
                @click="toggleSectionCollapse(idx)"
                @keydown.enter.prevent="toggleSectionCollapse(idx)"
                @keydown.space.prevent="toggleSectionCollapse(idx)"
                :class="{ clickable: isSectionCompleted(idx + 1) }"
              >
                <span class="section-number">{{
                  String(idx + 1).padStart(2, '0')
                }}</span>
                <h3 class="section-title">{{ section.title }}</h3>
                <svg
                  v-if="isSectionCompleted(idx + 1)"
                  class="collapse-icon"
                  :class="{ 'is-collapsed': collapsedSections.has(idx) }"
                  viewBox="0 0 24 24"
                  width="20"
                  height="20"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <polyline points="6 9 12 15 18 9"></polyline>
                </svg>
              </div>

              <div class="section-body" v-show="!collapsedSections.has(idx)">
                <!-- Completed Content -->
                <!-- eslint-disable-next-line vue/no-v-html -->
                <div
                  v-if="generatedSections[idx + 1]"
                  class="generated-content"
                  v-html="
                    DOMPurify.sanitize(
                      renderMarkdown(generatedSections[idx + 1])
                    )
                  "
                ></div>

                <!-- Loading State -->
                <div
                  v-else-if="currentSectionIndex === idx + 1"
                  class="loading-state"
                >
                  <div class="loading-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                      <circle
                        cx="12"
                        cy="12"
                        r="10"
                        stroke-width="4"
                        stroke="#E5E7EB"
                      ></circle>
                      <path
                        d="M12 2a10 10 0 0 1 10 10"
                        stroke-width="4"
                        stroke="#4B5563"
                        stroke-linecap="round"
                      ></path>
                    </svg>
                  </div>
                  <span class="loading-text"
                    >Generating{{ section.title }}...</span
                  >
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Waiting State -->
        <div v-if="!reportOutline" class="waiting-state">
          <div class="waiting-animation">
            <div class="waiting-ring"></div>
            <div class="waiting-ring"></div>
            <div class="waiting-ring"></div>
          </div>
          <span class="waiting-text">Waiting for Report Agent...</span>
        </div>
      </div>

      <!-- RIGHT PANEL: Workflow Timeline -->
      <div class="right-panel" ref="rightPanel">
        <div
          class="panel-header"
          :class="`panel-header--${activeStep.status}`"
          v-if="!isComplete"
        >
          <span class="header-dot" v-if="activeStep.status === 'active'"></span>
          <span class="header-index mono">{{ activeStep.noLabel }}</span>
          <span class="header-title">{{ activeStep.title }}</span>
          <span class="header-meta mono" v-if="activeStep.meta">{{
            activeStep.meta
          }}</span>
        </div>

        <!-- Workflow Overview (flat, status-based palette) -->
        <div
          class="workflow-overview"
          v-if="agentLogs.length > 0 || reportOutline"
        >
          <div class="workflow-metrics">
            <div class="metric">
              <span class="metric-label">Sections</span>
              <span class="metric-value mono"
                >{{ completedSections }}/{{ totalSections }}</span
              >
            </div>
            <div class="metric">
              <span class="metric-label">Elapsed</span>
              <span class="metric-value mono">{{ formatElapsedTime }}</span>
            </div>
            <div class="metric">
              <span class="metric-label">Tools</span>
              <span class="metric-value mono">{{ totalToolCalls }}</span>
            </div>
            <div class="metric metric-right">
              <span class="metric-pill" :class="`pill--${statusClass}`">{{
                statusText
              }}</span>
            </div>
          </div>

          <div class="workflow-steps" v-if="workflowSteps.length > 0">
            <div
              v-for="(step, sidx) in workflowSteps"
              :key="step.key"
              class="wf-step"
              :class="`wf-step--${step.status}`"
            >
              <div class="wf-step-connector">
                <div class="wf-step-dot"></div>
                <div
                  class="wf-step-line"
                  v-if="sidx < workflowSteps.length - 1"
                ></div>
              </div>

              <div class="wf-step-content">
                <div class="wf-step-title-row">
                  <span class="wf-step-index mono">{{ step.noLabel }}</span>
                  <span class="wf-step-title">{{ step.title }}</span>
                  <span class="wf-step-meta mono" v-if="step.meta">{{
                    step.meta
                  }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Next Step Button - Show after completion -->
          <button
            v-if="isComplete"
            class="next-step-btn"
            @click="goToInteraction"
          >
            <span>Enter into deep interaction</span>
            <svg
              viewBox="0 0 24 24"
              width="16"
              height="16"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <line x1="5" y1="12" x2="19" y2="12"></line>
              <polyline points="12 5 19 12 12 19"></polyline>
            </svg>
          </button>

          <div class="workflow-divider"></div>
        </div>

        <div class="workflow-timeline">
          <TransitionGroup name="timeline-item">
            <div
              v-for="(log, idx) in displayLogs"
              :key="log.timestamp + '-' + idx"
              class="timeline-item"
              :class="getTimelineItemClass(log, idx, displayLogs.length)"
            >
              <!-- Timeline Connector -->
              <div class="timeline-connector">
                <div
                  class="connector-dot"
                  :class="getConnectorClass(log, idx, displayLogs.length)"
                ></div>
                <div
                  class="connector-line"
                  v-if="idx < displayLogs.length - 1"
                ></div>
              </div>

              <!-- Timeline Content -->
              <div class="timeline-content">
                <div class="timeline-header">
                  <span class="action-label">{{
                    getActionLabel(log.action)
                  }}</span>
                  <span class="action-time">{{
                    formatTime(log.timestamp)
                  }}</span>
                </div>

                <!-- Action Body - Different for each type -->
                <div
                  class="timeline-body"
                  role="button"
                  tabindex="0"
                  :aria-expanded="!isLogCollapsed(log)"
                  :class="{ collapsed: isLogCollapsed(log) }"
                  @click="toggleLogExpand(log)"
                  @keydown.enter.prevent="toggleLogExpand(log)"
                  @keydown.space.prevent="toggleLogExpand(log)"
                >
                  <!-- Report Start -->
                  <template v-if="log.action === 'report_start'">
                    <div class="info-row">
                      <span class="info-key">Simulation</span>
                      <span class="info-val mono">{{
                        log.details?.simulation_id
                      }}</span>
                    </div>
                    <div
                      class="info-row"
                      v-if="log.details?.simulation_requirement"
                    >
                      <span class="info-key">Requirement</span>
                      <span class="info-val">{{
                        log.details.simulation_requirement
                      }}</span>
                    </div>
                  </template>

                  <!-- Planning -->
                  <template v-if="log.action === 'planning_start'">
                    <div class="status-message planning">
                      {{ log.details?.message }}
                    </div>
                  </template>
                  <template v-if="log.action === 'planning_complete'">
                    <div class="status-message success">
                      {{ log.details?.message }}
                    </div>
                    <div class="outline-badge" v-if="log.details?.outline">
                      {{ log.details.outline.sections?.length || 0 }} sections
                      planned
                    </div>
                  </template>

                  <!-- Section Start -->
                  <template v-if="log.action === 'section_start'">
                    <div class="section-tag">
                      <span class="tag-num">#{{ log.section_index }}</span>
                      <span class="tag-title">{{ log.section_title }}</span>
                    </div>
                  </template>

                  <!-- Section Content Generated (Content generation is completed, but the entire chapter may not be completed yet) -->
                  <template v-if="log.action === 'section_content'">
                    <div class="section-tag content-SYSTEM READY">
                      <svg
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path d="M12 20h9"></path>
                        <path
                          d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"
                        ></path>
                      </svg>
                      <span class="tag-title">{{ log.section_title }}</span>
                    </div>
                  </template>

                  <!-- Section Complete (Chapter generation completed) -->
                  <template v-if="log.action === 'section_complete'">
                    <div class="section-tag completed">
                      <svg
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <polyline points="20 6 9 17 4 12"></polyline>
                      </svg>
                      <span class="tag-title">{{ log.section_title }}</span>
                    </div>
                  </template>

                  <!-- Tool Call -->
                  <template v-if="log.action === 'tool_call'">
                    <div
                      class="tool-badge"
                      :class="'tool-' + getToolColor(log.details?.tool_name)"
                    >
                      <!-- Deep Insight - Lightbulb -->
                      <svg
                        v-if="
                          getToolIcon(log.details?.tool_name) === 'lightbulb'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path
                          d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.5V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.5A7 7 0 0 0 12 2z"
                        ></path>
                      </svg>
                      <!-- Panorama Search - Globe -->
                      <svg
                        v-else-if="
                          getToolIcon(log.details?.tool_name) === 'globe'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <circle cx="12" cy="12" r="10"></circle>
                        <path
                          d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
                        ></path>
                      </svg>
                      <!-- Agent Interview - Users -->
                      <svg
                        v-else-if="
                          getToolIcon(log.details?.tool_name) === 'users'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path
                          d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"
                        ></path>
                        <circle cx="9" cy="7" r="4"></circle>
                        <path
                          d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"
                        ></path>
                      </svg>
                      <!-- Quick Search - Zap -->
                      <svg
                        v-else-if="
                          getToolIcon(log.details?.tool_name) === 'zap'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <polygon
                          points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"
                        ></polygon>
                      </svg>
                      <!-- Graph Stats - Chart -->
                      <svg
                        v-else-if="
                          getToolIcon(log.details?.tool_name) === 'chart'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <line x1="18" y1="20" x2="18" y2="10"></line>
                        <line x1="12" y1="20" x2="12" y2="4"></line>
                        <line x1="6" y1="20" x2="6" y2="14"></line>
                      </svg>
                      <!-- Entity Query - Database -->
                      <svg
                        v-else-if="
                          getToolIcon(log.details?.tool_name) === 'database'
                        "
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
                        <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path>
                        <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
                      </svg>
                      <!-- Default - Tool -->
                      <svg
                        v-else
                        class="tool-icon"
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path
                          d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"
                        ></path>
                      </svg>
                      {{ getToolDisplayName(log.details?.tool_name) }}
                    </div>
                    <div
                      v-if="
                        log.details?.parameters &&
                        expandedLogs.has(log.timestamp)
                      "
                      class="tool-params"
                    >
                      <pre>{{ formatParams(log.details.parameters) }}</pre>
                    </div>
                  </template>

                  <!-- Tool Result -->
                  <template v-if="log.action === 'tool_result'">
                    <div
                      class="result-wrapper"
                      :class="'result-' + log.details?.tool_name"
                    >
                      <!-- Hide result-meta for tools that show stats in their own header -->
                      <div
                        v-if="
                          ![
                            'interview_agents',
                            'insight_forge',
                            'panorama_search',
                            'quick_search',
                          ].includes(log.details?.tool_name)
                        "
                        class="result-meta"
                      >
                        <span class="result-tool">{{
                          getToolDisplayName(log.details?.tool_name)
                        }}</span>
                        <span class="result-size">{{
                          formatResultSize(log.details?.result_length)
                        }}</span>
                      </div>

                      <!-- Structured Result Display -->
                      <div
                        v-if="!showRawResult[log.timestamp]"
                        class="result-structured"
                      >
                        <!-- Interview Agents - Special Display -->
                        <template
                          v-if="log.details?.tool_name === 'interview_agents'"
                        >
                          <InterviewDisplay
                            :result="parseInterview(log.details.result)"
                            :result-length="log.details?.result_length"
                          />
                        </template>

                        <!-- Insight Forge -->
                        <template
                          v-else-if="log.details?.tool_name === 'insight_forge'"
                        >
                          <InsightDisplay
                            :result="parseInsightForge(log.details.result)"
                            :result-length="log.details?.result_length"
                          />
                        </template>

                        <!-- Panorama Search -->
                        <template
                          v-else-if="
                            log.details?.tool_name === 'panorama_search'
                          "
                        >
                          <PanoramaDisplay
                            :result="parsePanorama(log.details.result)"
                            :result-length="log.details?.result_length"
                          />
                        </template>

                        <!-- Quick Search -->
                        <template
                          v-else-if="log.details?.tool_name === 'quick_search'"
                        >
                          <QuickSearchDisplay
                            :result="parseQuickSearch(log.details.result)"
                            :result-length="log.details?.result_length"
                          />
                        </template>

                        <!-- Default -->
                        <template v-else>
                          <pre class="raw-preview">{{
                            truncateText(log.details?.result, 300)
                          }}</pre>
                        </template>
                      </div>

                      <!-- Raw Result -->
                      <div v-else class="result-raw">
                        <pre>{{ log.details?.result }}</pre>
                      </div>
                    </div>
                  </template>

                  <!-- LLM Response -->
                  <template v-if="log.action === 'llm_response'">
                    <div class="llm-meta">
                      <span class="meta-tag"
                        >Iteration {{ log.details?.iteration }}</span
                      >
                      <span
                        class="meta-tag"
                        :class="{ active: log.details?.has_tool_calls }"
                      >
                        Tools: {{ log.details?.has_tool_calls ? 'Yes' : 'No' }}
                      </span>
                      <span
                        class="meta-tag"
                        :class="{
                          active: log.details?.has_final_answer,
                          'final-answer': log.details?.has_final_answer,
                        }"
                      >
                        Final:
                        {{ log.details?.has_final_answer ? 'Yes' : 'No' }}
                      </span>
                    </div>
                    <!-- When the answer is final, a special prompt is displayed -->
                    <div
                      v-if="log.details?.has_final_answer"
                      class="final-answer-hint"
                    >
                      <svg
                        viewBox="0 0 24 24"
                        width="14"
                        height="14"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <polyline points="20 6 9 17 4 12"></polyline>
                      </svg>
                      <span
                        >Section "{{ log.section_title }}" content
                        generated</span
                      >
                    </div>
                    <div
                      v-if="
                        expandedLogs.has(log.timestamp) && log.details?.response
                      "
                      class="llm-content"
                    >
                      <pre>{{ log.details.response }}</pre>
                    </div>
                  </template>

                  <!-- Report Complete -->
                  <template v-if="log.action === 'report_complete'">
                    <div class="complete-banner">
                      <svg
                        viewBox="0 0 24 24"
                        width="20"
                        height="20"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                        <polyline points="22 4 12 14.01 9 11.01"></polyline>
                      </svg>
                      <span>Report Generation Complete</span>
                    </div>
                  </template>
                </div>

                <!-- Footer: Elapsed Time + Action Buttons -->
                <div
                  class="timeline-footer"
                  v-if="
                    log.elapsed_seconds ||
                    (log.action === 'tool_call' && log.details?.parameters) ||
                    log.action === 'tool_result' ||
                    (log.action === 'llm_response' && log.details?.response)
                  "
                >
                  <span v-if="log.elapsed_seconds" class="elapsed-badge"
                    >+{{ log.elapsed_seconds.toFixed(1) }}s</span
                  >
                  <span v-else class="elapsed-time"></span>

                  <div class="footer-actions">
                    <!-- Tool Call: Show/Hide Params -->
                    <button
                      v-if="
                        log.action === 'tool_call' && log.details?.parameters
                      "
                      class="action-btn"
                      :aria-expanded="expandedLogs.has(log.timestamp)"
                      @click.stop="toggleLogExpand(log)"
                    >
                      {{
                        expandedLogs.has(log.timestamp)
                          ? 'Hide Params'
                          : 'Show Params'
                      }}
                    </button>

                    <!-- Tool Result: Raw/Structured View -->
                    <button
                      v-if="log.action === 'tool_result'"
                      class="action-btn"
                      :aria-expanded="!!showRawResult[log.timestamp]"
                      @click.stop="toggleRawResult(log.timestamp, $event)"
                    >
                      {{
                        showRawResult[log.timestamp]
                          ? 'Structured View'
                          : 'Raw Output'
                      }}
                    </button>

                    <!-- LLM Response: Show/Hide Response -->
                    <button
                      v-if="
                        log.action === 'llm_response' && log.details?.response
                      "
                      class="action-btn"
                      :aria-expanded="expandedLogs.has(log.timestamp)"
                      @click.stop="toggleLogExpand(log)"
                    >
                      {{
                        expandedLogs.has(log.timestamp)
                          ? 'Hide Response'
                          : 'Show Response'
                      }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </TransitionGroup>

          <!-- Empty State -->
          <div
            v-if="agentLogs.length === 0 && !isComplete"
            class="workflow-empty"
          >
            <div class="empty-pulse"></div>
            <span>Waiting for agent activity...</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom Console Logs -->
    <div class="console-logs">
      <div class="log-header">
        <span class="log-title">CONSOLE OUTPUT</span>
        <span class="log-id">{{ reportId || 'NO_REPORT' }}</span>
      </div>
      <div class="log-content" ref="logContent">
        <div class="log-line" v-for="(log, idx) in consoleLogs" :key="idx">
          <span class="log-msg" :class="getLogLevelClass(log)">{{ log }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import DOMPurify from 'dompurify';
import { marked } from 'marked';
import {
  ref,
  computed,
  watch,
  onMounted,
  onUnmounted,
  nextTick,
  h,
  reactive,
  shallowRef,
  triggerRef,
} from 'vue';
import { useRouter } from 'vue-router';
import { getAgentLog, getConsoleLog } from '../api/report';

const router = useRouter();

const props = defineProps({
  reportId: String,
  simulationId: String,
  systemLogs: Array,
});

const emit = defineEmits(['add-log', 'update-status']);

// Navigation
const goToInteraction = () => {
  if (props.reportId) {
    router.push({ name: 'Interaction', params: { reportId: props.reportId } });
  }
};

// State
const agentLogs = shallowRef([]);
const consoleLogs = shallowRef([]);
const agentLogLine = ref(0);
const consoleLogLine = ref(0);
const reportOutline = ref(null);
const currentSectionIndex = ref(null);
const generatedSections = ref({});
const expandedContent = ref(new Set());
const expandedLogs = ref(new Set());
const collapsedSections = ref(new Set());
const isComplete = ref(false);
const startTime = ref(null);
const leftPanel = ref(null);
const rightPanel = ref(null);
const logContent = ref(null);
const showRawResult = reactive({});

// Toggle functions
const toggleRawResult = (timestamp, event) => {
  // Save button position relative to viewport
  const button = event?.target;
  const buttonRect = button?.getBoundingClientRect();
  const buttonTopBeforeToggle = buttonRect?.top;

  // Switch status
  showRawResult[timestamp] = !showRawResult[timestamp];

  // wait DOM After updating, adjust the scroll position to keep the button in the same position
  if (button && buttonTopBeforeToggle !== undefined && rightPanel.value) {
    nextTick(() => {
      const newButtonRect = button.getBoundingClientRect();
      const buttonTopAfterToggle = newButtonRect.top;
      const scrollDelta = buttonTopAfterToggle - buttonTopBeforeToggle;

      // Adjust scroll position
      rightPanel.value.scrollTop += scrollDelta;
    });
  }
};

const toggleSectionContent = (idx) => {
  if (!generatedSections.value[idx + 1]) return;
  const newSet = new Set(expandedContent.value);
  if (newSet.has(idx)) {
    newSet.delete(idx);
  } else {
    newSet.add(idx);
  }
  expandedContent.value = newSet;
};

const toggleSectionCollapse = (idx) => {
  // Only completed chapters can be collapsed
  if (!generatedSections.value[idx + 1]) return;
  const newSet = new Set(collapsedSections.value);
  if (newSet.has(idx)) {
    newSet.delete(idx);
  } else {
    newSet.add(idx);
  }
  collapsedSections.value = newSet;
};

const toggleLogExpand = (log) => {
  const newSet = new Set(expandedLogs.value);
  if (newSet.has(log.timestamp)) {
    newSet.delete(log.timestamp);
  } else {
    newSet.add(log.timestamp);
  }
  expandedLogs.value = newSet;
};

const isLogCollapsed = (log) => {
  if (['tool_call', 'tool_result', 'llm_response'].includes(log.action)) {
    return !expandedLogs.value.has(log.timestamp);
  }
  return false;
};

// Tool configurations with display names and colors
const toolConfig = {
  insight_forge: {
    name: 'Deep Insight',
    color: 'purple',
    icon: 'lightbulb', // light bulb icon - represents insight
  },
  panorama_search: {
    name: 'Panorama Search',
    color: 'blue',
    icon: 'globe', // Earth icon - Represents panoramic search
  },
  interview_agents: {
    name: 'Agent Interview',
    color: 'green',
    icon: 'users', // user icon - representative dialogue
  },
  quick_search: {
    name: 'Quick Search',
    color: 'gray',
    icon: 'zap', // lightning icon - stands for fast
  },
  get_graph_statistics: {
    name: 'Graph Stats',
    color: 'cyan',
    icon: 'chart', // chart icon - representative statistics
  },
  get_entities_by_type: {
    name: 'Entity Query',
    color: 'pink',
    icon: 'database', // Database icon - Represent entity
  },
};

const getToolDisplayName = (toolName) => {
  return toolConfig[toolName]?.name || toolName;
};

const getToolColor = (toolName) => {
  return toolConfig[toolName]?.color || 'gray';
};

const getToolIcon = (toolName) => {
  return toolConfig[toolName]?.icon || 'tool';
};

// Parse functions
const parseInsightForge = (text) => {
  const result = {
    query: '',
    simulationRequirement: '',
    stats: { facts: 0, entities: 0, relationships: 0 },
    subQueries: [],
    facts: [],
    entities: [],
    relations: [],
  };

  try {
    // Extract analysis issues
    const queryMatch = text.match(/Analyze the problem:\s*(.+?)(?:\n|$)/);
    if (queryMatch) result.query = queryMatch[1].trim();

    // Extract prediction scenarios
    const reqMatch = text.match(/Prediction scenarios:\s*(.+?)(?:\n|$)/);
    if (reqMatch) result.simulationRequirement = reqMatch[1].trim();

    // Extract statistics - match"Relevant prediction facts: Xstrip"Format
    const factMatch = text.match(/Relevant prediction facts:\s*(\d+)/);
    const entityMatch = text.match(/Involved entities:\s*(\d+)/);
    const relMatch = text.match(/relationship chain:\s*(\d+)/);
    if (factMatch) result.stats.facts = parseInt(factMatch[1]);
    if (entityMatch) result.stats.entities = parseInt(entityMatch[1]);
    if (relMatch) result.stats.relationships = parseInt(relMatch[1]);

    // Extract subproblems - Complete extraction, no limit on quantity
    const subQSection = text.match(
      /### Analytical sub-problems\n([\s\S]*?)(?=\n###|$)/
    );
    if (subQSection) {
      const lines = subQSection[1].split('\n').filter((l) => l.match(/^\d+\./));
      result.subQueries = lines
        .map((l) => l.replace(/^\d+\.\s*/, '').trim())
        .filter(Boolean);
    }

    // Extract key facts - Complete extraction, no limit on quantity
    const factsSection = text.match(
      /### Key facts[\s\S]*?\n([\s\S]*?)(?=\n###|$)/
    );
    if (factsSection) {
      const lines = factsSection[1]
        .split('\n')
        .filter((l) => l.match(/^\d+\./));
      result.facts = lines
        .map((l) => {
          const match = l.match(/^\d+\.\s*"?(.+?)"?\s*$/);
          return match
            ? match[1].replace(/^"|"$/g, '').trim()
            : l.replace(/^\d+\.\s*/, '').trim();
        })
        .filter(Boolean);
    }

    // Extract core entities - Full extraction, including summary and relevant fact count
    const entitySection = text.match(/### Core entity\n([\s\S]*?)(?=\n###|$)/);
    if (entitySection) {
      const entityText = entitySection[1];
      // according to "- **" Split solid blocks
      const entityBlocks = entityText
        .split(/\n(?=- \*\*)/)
        .filter((b) => b.trim().startsWith('- **'));
      result.entities = entityBlocks
        .map((block) => {
          const nameMatch = block.match(/^-\s*\*\*(.+?)\*\*\s*\((.+?)\)/);
          const summaryMatch = block.match(/summary:\s*"?(.+?)"?(?:\n|$)/);
          const relatedMatch = block.match(/Relevant facts:\s*(\d+)/);
          return {
            name: nameMatch ? nameMatch[1].trim() : '',
            type: nameMatch ? nameMatch[2].trim() : '',
            summary: summaryMatch ? summaryMatch[1].trim() : '',
            relatedFactsCount: relatedMatch ? parseInt(relatedMatch[1]) : 0,
          };
        })
        .filter((e) => e.name);
    }

    // Extract relationship chain - Complete extraction, no limit on quantity
    const relSection = text.match(
      /### Relationship chain\n([\s\S]*?)(?=\n###|$)/
    );
    if (relSection) {
      const lines = relSection[1]
        .split('\n')
        .filter((l) => l.trim().startsWith('-'));
      result.relations = lines
        .map((l) => {
          const match = l.match(/^-\s*(.+?)\s*--\[(.+?)\]-->\s*(.+)$/);
          if (match) {
            return {
              source: match[1].trim(),
              relation: match[2].trim(),
              target: match[3].trim(),
            };
          }
          return null;
        })
        .filter(Boolean);
    }
  } catch (e) {
    console.warn('Parse insight_forge failed:', e);
  }

  return result;
};

const parsePanorama = (text) => {
  const result = {
    query: '',
    stats: { nodes: 0, edges: 0, activeFacts: 0, historicalFacts: 0 },
    activeFacts: [],
    historicalFacts: [],
    entities: [],
  };

  try {
    // Extract query
    const queryMatch = text.match(/Query:\s*(.+?)(?:\n|$)/);
    if (queryMatch) result.query = queryMatch[1].trim();

    // Extract statistics
    const nodesMatch = text.match(/Total number of nodes:\s*(\d+)/);
    const edgesMatch = text.match(/Total number of edges:\s*(\d+)/);
    const activeMatch = text.match(/current valid facts:\s*(\d+)/);
    const histMatch = text.match(/history\/expired fact:\s*(\d+)/);
    if (nodesMatch) result.stats.nodes = parseInt(nodesMatch[1]);
    if (edgesMatch) result.stats.edges = parseInt(edgesMatch[1]);
    if (activeMatch) result.stats.activeFacts = parseInt(activeMatch[1]);
    if (histMatch) result.stats.historicalFacts = parseInt(histMatch[1]);

    // Extract currently valid facts - Complete extraction, no limit on quantity
    const activeSection = text.match(
      /### [Current valid facts][\s\S]*?\n([\s\S]*?)(?=\n###|$)/
    );
    if (activeSection) {
      const lines = activeSection[1]
        .split('\n')
        .filter((l) => l.match(/^\d+\./));
      result.activeFacts = lines
        .map((l) => {
          // Remove numbers and quotes
          const factText = l
            .replace(/^\d+\.\s*/, '')
            .replace(/^"|"$/g, '')
            .trim();
          return factText;
        })
        .filter(Boolean);
    }

    // Extract history/expired fact - Complete extraction, no limit on quantity
    const histSection = text.match(
      /### history\/Expired facts][\s\S]*?\n([\s\S]*?)(?=\n###|$)/
    );
    if (histSection) {
      const lines = histSection[1].split('\n').filter((l) => l.match(/^\d+\./));
      result.historicalFacts = lines
        .map((l) => {
          const factText = l
            .replace(/^\d+\.\s*/, '')
            .replace(/^"|"$/g, '')
            .trim();
          return factText;
        })
        .filter(Boolean);
    }

    // Extract entities involved - Complete extraction, no limit on quantity
    const entitySection = text.match(
      /### [Involved entities]\n([\s\S]*?)(?=\n###|$)/
    );
    if (entitySection) {
      const lines = entitySection[1]
        .split('\n')
        .filter((l) => l.trim().startsWith('-'));
      result.entities = lines
        .map((l) => {
          const match = l.match(/^-\s*\*\*(.+?)\*\*\s*\((.+?)\)/);
          if (match) return { name: match[1].trim(), type: match[2].trim() };
          return null;
        })
        .filter(Boolean);
    }
  } catch (e) {
    console.warn('Parse panorama failed:', e);
  }

  return result;
};

const parseInterview = (text) => {
  const result = {
    topic: '',
    agentCount: '',
    successCount: 0,
    totalCount: 0,
    selectionReason: '',
    interviews: [],
    summary: '',
  };

  try {
    // Extract interview topics
    const topicMatch = text.match(/\*\*Interview topics:\*\*\s*(.+?)(?:\n|$)/);
    if (topicMatch) result.topic = topicMatch[1].trim();

    // Extract the number of people interviewed (e.g. "5 / 9 bit simulationAgent"
    const countMatch = text.match(
      /\*\*Number of interviews:\*\*\s*(\d+)\s*\/\s*(\d+)/
    );
    if (countMatch) {
      result.successCount = parseInt(countMatch[1]);
      result.totalCount = parseInt(countMatch[2]);
      result.agentCount = `${countMatch[1]} / ${countMatch[2]}`;
    }

    // Extract reasons for selecting interviewees
    const reasonMatch = text.match(
      /### Reasons for selecting interviewees\n([\s\S]*?)(?=\n---\n|\n### Interview transcript)/
    );
    if (reasonMatch) {
      result.selectionReason = reasonMatch[1].trim();
    }

    // Analyze the reasons for each person’s choice
    const parseIndividualReasons = (reasonText) => {
      const reasons = {};
      if (!reasonText) return reasons;

      const lines = reasonText.split(/\n+/);
      let currentName = null;
      let currentReason = [];

      for (const line of lines) {
        let headerMatch = null; // eslint-disable-line no-useless-assignment
        let name = null;
        let reasonStart = null;

        // Format1: number. **name(index=X**:reason
        // For example: 1. **Alumni_345index=1**: As an alumnus of Wuhan University...
        headerMatch = line.match(
          /^\d+\.\s*\*\*([^*(]+)(?:[(]index\s*=?\s*\d+[)])?\*\*[:]\s*(.*)/
        );
        if (headerMatch) {
          name = headerMatch[1].trim();
          reasonStart = headerMatch[2];
        }

        // Format2: - Select name (index X):reason
        // For example: - Select parent_601index 0): As a representative of the parent group...
        if (!headerMatch) {
          headerMatch = line.match(
            /^-\s*choose([^(]+)(?:[(]index\s*=?\s*\d+[)])?[:]\s*(.*)/
          );
          if (headerMatch) {
            name = headerMatch[1].trim();
            reasonStart = headerMatch[2];
          }
        }

        // Format3: - **name(index X**:reason
        // For example: - **parents_601index 0**: As a representative of the parent group...
        if (!headerMatch) {
          headerMatch = line.match(
            /^-\s*\*\*([^*(]+)(?:[(]index\s*=?\s*\d+[)])?\*\*[:]\s*(.*)/
          );
          if (headerMatch) {
            name = headerMatch[1].trim();
            reasonStart = headerMatch[2];
          }
        }

        if (name) {
          // The reason for saving the last person
          if (currentName && currentReason.length > 0) {
            reasons[currentName] = currentReason.join(' ').trim();
          }
          // start new people
          currentName = name;
          currentReason = reasonStart ? [reasonStart.trim()] : [];
        } else if (
          currentName &&
          line.trim() &&
          !line.match(/^Not selected|^To sum up|^final choice/)
        ) {
          // continuation of reasons (excluding concluding paragraphs)
          currentReason.push(line.trim());
        }
      }

      // Reasons to save the last person
      if (currentName && currentReason.length > 0) {
        reasons[currentName] = currentReason.join(' ').trim();
      }

      return reasons;
    };

    const individualReasons = parseIndividualReasons(result.selectionReason);

    // Extract each interview transcript
    const interviewBlocks = text
      .split(/#### interview #\d+:/)
      .filter((_, i) => i > 0);

    interviewBlocks.forEach((block, index) => {
      const interview = {
        num: index + 1,
        title: '',
        name: '',
        role: '',
        bio: '',
        selectionReason: '',
        questions: [],
        twitterAnswer: '',
        redditAnswer: '',
        quotes: [],
      };

      // Extract the title (such as "student""education practitioner" wait)
      const titleMatch = block.match(/^(.+?)\n/);
      if (titleMatch) interview.title = titleMatch[1].trim();

      // Extract names and roles
      const nameRoleMatch = block.match(/\*\*(.+?)\*\*\s*\((.+?)\)/);
      if (nameRoleMatch) {
        interview.name = nameRoleMatch[1].trim();
        interview.role = nameRoleMatch[2].trim();
        // Set the reason for the person's selection
        interview.selectionReason = individualReasons[interview.name] || '';
      }

      // Extraction introduction
      const bioMatch = block.match(/_Introduction:\s*([\s\S]*?)_\n/);
      if (bioMatch) {
        interview.bio = bioMatch[1].trim().replace(/\.\.\.$/, '...');
      }

      // Extract question list
      const qMatch = block.match(
        /\*\*Q:\*\*\s*([\s\S]*?)(?=\n\n\*\*A:\*\*|\*\*A:\*\*)/
      );
      if (qMatch) {
        const qText = qMatch[1].trim();
        // Split questions by number
        const questions = qText.split(/\n\d+\.\s+/).filter((q) => q.trim());
        if (questions.length > 0) {
          // If the first question is preceded by"1.", requiring special treatment
          const firstQ = qText.match(/^1\.\s+(.+)/);
          if (firstQ) {
            interview.questions = [
              firstQ[1].trim(),
              ...questions.filter((_, i) => i > 0).map((q) => q.trim()),
            ];
          } else {
            interview.questions = questions.map((q) => q.trim());
          }
        }
      }

      // Extract answers - pointTwitterandReddit
      const answerMatch = block.match(
        /\*\*A:\*\*\s*([\s\S]*?)(?=\*\*Key Quotes|$)/
      );
      if (answerMatch) {
        const answerText = answerMatch[1].trim();

        // separationTwitterandRedditanswer
        const twitterMatch = answerText.match(
          /TwitterPlatform answer]\n?([\s\S]*?)(?=RedditPlatform answer]|$)/
        );
        const redditMatch = answerText.match(
          /RedditPlatform answer]\n?([\s\S]*?)$/
        );

        if (twitterMatch) {
          interview.twitterAnswer = twitterMatch[1].trim();
        }
        if (redditMatch) {
          interview.redditAnswer = redditMatch[1].trim();
        }

        // Platform fallback logic (compatible with old format: when there is only one platform tag)
        if (!twitterMatch && redditMatch) {
          // only Reddit Answer, only copied as default display when it is not default text
          if (
            interview.redditAnswer &&
            interview.redditAnswer !== '(The platform did not receive a reply)'
          ) {
            interview.twitterAnswer = interview.redditAnswer;
          }
        } else if (twitterMatch && !redditMatch) {
          if (
            interview.twitterAnswer &&
            interview.twitterAnswer !== '(The platform did not receive a reply)'
          ) {
            interview.redditAnswer = interview.twitterAnswer;
          }
        } else if (!twitterMatch && !redditMatch) {
          // No sub-platform mark (very old format), as a whole answer
          interview.twitterAnswer = answerText;
        }
      }

      // Extract key quotes (compatible with multiple quote formats)
      const quotesMatch = block.match(
        /\*\*Key Quotes:\*\*\n([\s\S]*?)(?=\n---|\n####|$)/
      );
      if (quotesMatch) {
        const quotesText = quotesMatch[1];
        // priority matching > "text" Format
        let quoteMatches = quotesText.match(/> "([^"]+)"/g);
        // fallback: match > "text" or > \u201Ctext\u201D(Western quotation marks)
        if (!quoteMatches) {
          quoteMatches = quotesText.match(
            /> [\u201C""]([^\u201D""]+)[\u201D""]/g
          );
        }
        if (quoteMatches) {
          interview.quotes = quoteMatches
            .map((q) => q.replace(/^> [\u201C""]|[\u201D""]$/g, '').trim())
            .filter((q) => q);
        }
      }

      if (interview.name || interview.title) {
        result.interviews.push(interview);
      }
    });

    // Extract interview excerpts
    const summaryMatch = text.match(
      /### Interview summary and key points\n([\s\S]*?)$/
    );
    if (summaryMatch) {
      result.summary = summaryMatch[1].trim();
    }
  } catch (e) {
    console.warn('Parse interview failed:', e);
  }

  return result;
};

const parseQuickSearch = (text) => {
  const result = {
    query: '',
    count: 0,
    facts: [],
    edges: [],
    nodes: [],
  };

  try {
    // Extract search query
    const queryMatch = text.match(/search query:\s*(.+?)(?:\n|$)/);
    if (queryMatch) result.query = queryMatch[1].trim();

    // Number of extracted results
    const countMatch = text.match(/turn up\s*(\d+)\s*strip/);
    if (countMatch) result.count = parseInt(countMatch[1]);

    // Extract relevant facts - Complete extraction, no limit on quantity
    const factsSection = text.match(/### Relevant facts:\n([\s\S]*)$/);
    if (factsSection) {
      const lines = factsSection[1]
        .split('\n')
        .filter((l) => l.match(/^\d+\./));
      result.facts = lines
        .map((l) => l.replace(/^\d+\.\s*/, '').trim())
        .filter(Boolean);
    }

    // Try to extract side information (if any)
    const edgesSection = text.match(
      /### Relevant edges:\n([\s\S]*?)(?=\n###|$)/
    );
    if (edgesSection) {
      const lines = edgesSection[1]
        .split('\n')
        .filter((l) => l.trim().startsWith('-'));
      result.edges = lines
        .map((l) => {
          const match = l.match(/^-\s*(.+?)\s*--\[(.+?)\]-->\s*(.+)$/);
          if (match) {
            return {
              source: match[1].trim(),
              relation: match[2].trim(),
              target: match[3].trim(),
            };
          }
          return null;
        })
        .filter(Boolean);
    }

    // Try to extract node information if available
    const nodesSection = text.match(
      /### Related nodes:\n([\s\S]*?)(?=\n###|$)/
    );
    if (nodesSection) {
      const lines = nodesSection[1]
        .split('\n')
        .filter((l) => l.trim().startsWith('-'));
      result.nodes = lines
        .map((l) => {
          const match = l.match(/^-\s*\*\*(.+?)\*\*\s*\((.+?)\)/);
          if (match) return { name: match[1].trim(), type: match[2].trim() };
          const simpleMatch = l.match(/^-\s*(.+)$/);
          if (simpleMatch) return { name: simpleMatch[1].trim(), type: '' };
          return null;
        })
        .filter(Boolean);
    }
  } catch (e) {
    console.warn('Parse quick_search failed:', e);
  }

  return result;
};

// ========== Sub Components ==========

// Insight Display Component - Enhanced with full data rendering (Interview-like style)
const InsightDisplay = {
  props: ['result', 'resultLength'],
  setup(props) {
    const activeTab = ref('facts'); // 'facts', 'entities', 'relations', 'subqueries'
    const expandedFacts = ref(false);
    const expandedEntities = ref(false);
    const expandedRelations = ref(false);
    const INITIAL_SHOW_COUNT = 5;

    // Format result size for display
    const formatSize = (length) => {
      if (!length) return '';
      if (length >= 1000) {
        return `${(length / 1000).toFixed(1)}k chars`;
      }
      return `${length} chars`;
    };

    return () =>
      h('div', { class: 'insight-display' }, [
        // Header Section - like interview header
        h('div', { class: 'insight-header' }, [
          h('div', { class: 'header-main' }, [
            h('div', { class: 'header-title' }, 'Deep Insight'),
            h('div', { class: 'header-stats' }, [
              h('span', { class: 'stat-item' }, [
                h(
                  'span',
                  { class: 'stat-value' },
                  props.result.stats.facts || props.result.facts.length
                ),
                h('span', { class: 'stat-label' }, 'Facts'),
              ]),
              h('span', { class: 'stat-divider' }, '/'),
              h('span', { class: 'stat-item' }, [
                h(
                  'span',
                  { class: 'stat-value' },
                  props.result.stats.entities || props.result.entities.length
                ),
                h('span', { class: 'stat-label' }, 'Entities'),
              ]),
              h('span', { class: 'stat-divider' }, '/'),
              h('span', { class: 'stat-item' }, [
                h(
                  'span',
                  { class: 'stat-value' },
                  props.result.stats.relationships ||
                    props.result.relations.length
                ),
                h('span', { class: 'stat-label' }, 'Relations'),
              ]),
              props.resultLength && h('span', { class: 'stat-divider' }, '·'),
              props.resultLength &&
                h(
                  'span',
                  { class: 'stat-size' },
                  formatSize(props.resultLength)
                ),
            ]),
          ]),
          props.result.query &&
            h('div', { class: 'header-topic' }, props.result.query),
          props.result.simulationRequirement &&
            h('div', { class: 'header-scenario' }, [
              h('span', { class: 'scenario-label' }, 'Prediction scenarios: '),
              h(
                'span',
                { class: 'scenario-text' },
                props.result.simulationRequirement
              ),
            ]),
        ]),

        // Tab Navigation
        h('div', { class: 'insight-tabs' }, [
          h(
            'button',
            {
              class: ['insight-tab', { active: activeTab.value === 'facts' }],
              onClick: () => {
                activeTab.value = 'facts';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `current key memory (${props.result.facts.length})`
              ),
            ]
          ),
          h(
            'button',
            {
              class: [
                'insight-tab',
                { active: activeTab.value === 'entities' },
              ],
              onClick: () => {
                activeTab.value = 'entities';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `core entity (${props.result.entities.length})`
              ),
            ]
          ),
          h(
            'button',
            {
              class: [
                'insight-tab',
                { active: activeTab.value === 'relations' },
              ],
              onClick: () => {
                activeTab.value = 'relations';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `relationship chain (${props.result.relations.length})`
              ),
            ]
          ),
          props.result.subQueries.length > 0 &&
            h(
              'button',
              {
                class: [
                  'insight-tab',
                  { active: activeTab.value === 'subqueries' },
                ],
                onClick: () => {
                  activeTab.value = 'subqueries';
                },
              },
              [
                h(
                  'span',
                  { class: 'tab-label' },
                  `subproblem (${props.result.subQueries.length})`
                ),
              ]
            ),
        ]),

        // Tab Content
        h('div', { class: 'insight-content' }, [
          // Facts Tab
          activeTab.value === 'facts' &&
            props.result.facts.length > 0 &&
            h('div', { class: 'facts-panel' }, [
              h('div', { class: 'panel-header' }, [
                h(
                  'span',
                  { class: 'panel-title' },
                  'Latest key facts associated in temporal memory'
                ),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.facts.length} strip`
                ),
              ]),
              h(
                'div',
                { class: 'facts-list' },
                (expandedFacts.value ||
                props.result.facts.length <= INITIAL_SHOW_COUNT
                  ? props.result.facts
                  : props.result.facts.filter(
                      (_, idx) => idx < INITIAL_SHOW_COUNT
                    )
                ).map((fact, i) =>
                  h('div', { class: 'fact-item', key: i }, [
                    h('span', { class: 'fact-number' }, i + 1),
                    h('div', { class: 'fact-content' }, fact),
                  ])
                )
              ),
              props.result.facts.length > INITIAL_SHOW_COUNT &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedFacts.value = !expandedFacts.value;
                    },
                  },
                  expandedFacts.value
                    ? `close ▲`
                    : `Expand all ${props.result.facts.length} strip ▼`
                ),
            ]),

          // Entities Tab
          activeTab.value === 'entities' &&
            props.result.entities.length > 0 &&
            h('div', { class: 'entities-panel' }, [
              h('div', { class: 'panel-header' }, [
                h('span', { class: 'panel-title' }, 'core entity'),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.entities.length} indivual`
                ),
              ]),
              h(
                'div',
                { class: 'entities-grid' },
                props.result.entities
                  .filter(
                    (_, i) =>
                      expandedEntities.value ||
                      props.result.entities.length <= 12 ||
                      i < 12
                  )
                  .map((entity, i) =>
                    h(
                      'div',
                      {
                        class: 'entity-tag',
                        key: i,
                        title: entity.summary || '',
                      },
                      [
                        h('span', { class: 'entity-name' }, entity.name),
                        h('span', { class: 'entity-type' }, entity.type),
                        entity.relatedFactsCount > 0 &&
                          h(
                            'span',
                            { class: 'entity-fact-count' },
                            `${entity.relatedFactsCount}strip`
                          ),
                      ]
                    )
                  )
              ),
              props.result.entities.length > 12 &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedEntities.value = !expandedEntities.value;
                    },
                  },
                  expandedEntities.value
                    ? `close ▲`
                    : `Expand all ${props.result.entities.length} indivual ▼`
                ),
            ]),

          // Relations Tab
          activeTab.value === 'relations' &&
            props.result.relations.length > 0 &&
            h('div', { class: 'relations-panel' }, [
              h('div', { class: 'panel-header' }, [
                h('span', { class: 'panel-title' }, 'relationship chain'),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.relations.length} strip`
                ),
              ]),
              h(
                'div',
                { class: 'relations-list' },
                (expandedRelations.value ||
                props.result.relations.length <= INITIAL_SHOW_COUNT
                  ? props.result.relations
                  : props.result.relations.filter(
                      (_, idx) => idx < INITIAL_SHOW_COUNT
                    )
                ).map((rel, i) =>
                  h('div', { class: 'relation-item', key: i }, [
                    h('span', { class: 'rel-source' }, rel.source),
                    h('span', { class: 'rel-arrow' }, [
                      h('span', { class: 'rel-line' }),
                      h('span', { class: 'rel-label' }, rel.relation),
                      h('span', { class: 'rel-line' }),
                    ]),
                    h('span', { class: 'rel-target' }, rel.target),
                  ])
                )
              ),
              props.result.relations.length > INITIAL_SHOW_COUNT &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedRelations.value = !expandedRelations.value;
                    },
                  },
                  expandedRelations.value
                    ? `close ▲`
                    : `Expand all ${props.result.relations.length} strip ▼`
                ),
            ]),

          // Sub-queries Tab
          activeTab.value === 'subqueries' &&
            props.result.subQueries.length > 0 &&
            h('div', { class: 'subqueries-panel' }, [
              h('div', { class: 'panel-header' }, [
                h(
                  'span',
                  { class: 'panel-title' },
                  'Drift query generation analysis subproblem'
                ),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.subQueries.length} indivual`
                ),
              ]),
              h(
                'div',
                { class: 'subqueries-list' },
                props.result.subQueries.map((sq, i) =>
                  h('div', { class: 'subquery-item', key: i }, [
                    h('span', { class: 'subquery-number' }, `Q${i + 1}`),
                    h('div', { class: 'subquery-text' }, sq),
                  ])
                )
              ),
            ]),

          // Empty state
          activeTab.value === 'facts' &&
            props.result.facts.length === 0 &&
            h('div', { class: 'empty-state' }, 'No current key memory'),
          activeTab.value === 'entities' &&
            props.result.entities.length === 0 &&
            h('div', { class: 'empty-state' }, 'No core entity yet'),
          activeTab.value === 'relations' &&
            props.result.relations.length === 0 &&
            h('div', { class: 'empty-state' }, 'No relationship link yet'),
        ]),
      ]);
  },
};

// Panorama Display Component - Enhanced with Active/Historical tabs
const PanoramaDisplay = {
  props: ['result', 'resultLength'],
  setup(props) {
    const activeTab = ref('active'); // 'active', 'historical', 'entities'
    const expandedActive = ref(false);
    const expandedHistorical = ref(false);
    const expandedEntities = ref(false);
    const INITIAL_SHOW_COUNT = 5;

    // Format result size for display
    const formatSize = (length) => {
      if (!length) return '';
      if (length >= 1000) {
        return `${(length / 1000).toFixed(1)}k chars`;
      }
      return `${length} chars`;
    };

    return () =>
      h('div', { class: 'panorama-display' }, [
        // Header Section
        h('div', { class: 'panorama-header' }, [
          h('div', { class: 'header-main' }, [
            h('div', { class: 'header-title' }, 'Panorama Search'),
            h('div', { class: 'header-stats' }, [
              h('span', { class: 'stat-item' }, [
                h('span', { class: 'stat-value' }, props.result.stats.nodes),
                h('span', { class: 'stat-label' }, 'Nodes'),
              ]),
              h('span', { class: 'stat-divider' }, '/'),
              h('span', { class: 'stat-item' }, [
                h('span', { class: 'stat-value' }, props.result.stats.edges),
                h('span', { class: 'stat-label' }, 'Edges'),
              ]),
              props.resultLength && h('span', { class: 'stat-divider' }, '·'),
              props.resultLength &&
                h(
                  'span',
                  { class: 'stat-size' },
                  formatSize(props.resultLength)
                ),
            ]),
          ]),
          props.result.query &&
            h('div', { class: 'header-topic' }, props.result.query),
        ]),

        // Tab Navigation
        h('div', { class: 'panorama-tabs' }, [
          h(
            'button',
            {
              class: ['panorama-tab', { active: activeTab.value === 'active' }],
              onClick: () => {
                activeTab.value = 'active';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `Current valid memory (${props.result.activeFacts.length})`
              ),
            ]
          ),
          h(
            'button',
            {
              class: [
                'panorama-tab',
                { active: activeTab.value === 'historical' },
              ],
              onClick: () => {
                activeTab.value = 'historical';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `historical memory (${props.result.historicalFacts.length})`
              ),
            ]
          ),
          h(
            'button',
            {
              class: [
                'panorama-tab',
                { active: activeTab.value === 'entities' },
              ],
              onClick: () => {
                activeTab.value = 'entities';
              },
            },
            [
              h(
                'span',
                { class: 'tab-label' },
                `Involved entities (${props.result.entities.length})`
              ),
            ]
          ),
        ]),

        // Tab Content
        h('div', { class: 'panorama-content' }, [
          // Active Facts Tab
          activeTab.value === 'active' &&
            h('div', { class: 'facts-panel active-facts' }, [
              h('div', { class: 'panel-header' }, [
                h('span', { class: 'panel-title' }, 'Current valid memory'),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.activeFacts.length} strip`
                ),
              ]),
              props.result.activeFacts.length > 0
                ? h(
                    'div',
                    { class: 'facts-list' },
                    (expandedActive.value ||
                    props.result.activeFacts.length <= INITIAL_SHOW_COUNT
                      ? props.result.activeFacts
                      : props.result.activeFacts.filter(
                          (_, idx) => idx < INITIAL_SHOW_COUNT
                        )
                    ).map((fact, i) =>
                      h('div', { class: 'fact-item active', key: i }, [
                        h('span', { class: 'fact-number' }, i + 1),
                        h('div', { class: 'fact-content' }, fact),
                      ])
                    )
                  )
                : h(
                    'div',
                    { class: 'empty-state' },
                    'There is currently no valid memory'
                  ),
              props.result.activeFacts.length > INITIAL_SHOW_COUNT &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedActive.value = !expandedActive.value;
                    },
                  },
                  expandedActive.value
                    ? `close ▲`
                    : `Expand all ${props.result.activeFacts.length} strip ▼`
                ),
            ]),

          // Historical Facts Tab
          activeTab.value === 'historical' &&
            h('div', { class: 'facts-panel historical-facts' }, [
              h('div', { class: 'panel-header' }, [
                h('span', { class: 'panel-title' }, 'historical memory'),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.historicalFacts.length} strip`
                ),
              ]),
              props.result.historicalFacts.length > 0
                ? h(
                    'div',
                    { class: 'facts-list' },
                    (expandedHistorical.value ||
                    props.result.historicalFacts.length <= INITIAL_SHOW_COUNT
                      ? props.result.historicalFacts
                      : props.result.historicalFacts.filter(
                          (_, idx) => idx < INITIAL_SHOW_COUNT
                        )
                    ).map((fact, i) =>
                      h('div', { class: 'fact-item historical', key: i }, [
                        h('span', { class: 'fact-number' }, i + 1),
                        h('div', { class: 'fact-content' }, [
                          // Try to extract time information [time - time]
                          (() => {
                            const timeMatch = fact.match(/^\[(.+?)\]\s*(.*)$/);
                            if (timeMatch) {
                              return [
                                h('span', { class: 'fact-time' }, timeMatch[1]),
                                h('span', { class: 'fact-text' }, timeMatch[2]),
                              ];
                            }
                            return h('span', { class: 'fact-text' }, fact);
                          })(),
                        ]),
                      ])
                    )
                  )
                : h(
                    'div',
                    { class: 'empty-state' },
                    'No historical memory yet'
                  ),
              props.result.historicalFacts.length > INITIAL_SHOW_COUNT &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedHistorical.value = !expandedHistorical.value;
                    },
                  },
                  expandedHistorical.value
                    ? `close ▲`
                    : `Expand all ${props.result.historicalFacts.length} strip ▼`
                ),
            ]),

          // Entities Tab
          activeTab.value === 'entities' &&
            h('div', { class: 'entities-panel' }, [
              h('div', { class: 'panel-header' }, [
                h('span', { class: 'panel-title' }, 'Involved entities'),
                h(
                  'span',
                  { class: 'panel-count' },
                  `common ${props.result.entities.length} indivual`
                ),
              ]),
              props.result.entities.length > 0
                ? h(
                    'div',
                    { class: 'entities-grid' },
                    props.result.entities
                      .filter(
                        (_, i) =>
                          expandedEntities.value ||
                          props.result.entities.length <= 8 ||
                          i < 8
                      )
                      .map((entity, i) =>
                        h('div', { class: 'entity-tag', key: i }, [
                          h('span', { class: 'entity-name' }, entity.name),
                          entity.type &&
                            h('span', { class: 'entity-type' }, entity.type),
                        ])
                      )
                  )
                : h(
                    'div',
                    { class: 'empty-state' },
                    'No entities involved yet'
                  ),
              props.result.entities.length > 8 &&
                h(
                  'button',
                  {
                    class: 'expand-btn',
                    onClick: () => {
                      expandedEntities.value = !expandedEntities.value;
                    },
                  },
                  expandedEntities.value
                    ? `close ▲`
                    : `Expand all ${props.result.entities.length} indivual ▼`
                ),
            ]),
        ]),
      ]);
  },
};

// Interview Display Component - Conversation Style (Q&A Format)
const InterviewDisplay = {
  props: ['result', 'resultLength'],
  setup(props) {
    // Format result size for display
    const formatSize = (length) => {
      if (!length) return '';
      if (length >= 1000) {
        return `${(length / 1000).toFixed(1)}k chars`;
      }
      return `${length} chars`;
    };

    // Clean quote text - remove leading list numbers to avoid double numbering
    const cleanQuoteText = (text) => {
      if (!text) return '';
      // Remove leading patterns like "1. ", "2. ", "1", "1", "(1)" etc.
      return text.replace(/^\s*\d+[.\\)]\s*/, '').trim();
    };

    const activeIndex = ref(0);
    const expandedAnswers = ref(new Set());
    // for each question-Answer to Maintaining independent platform selection status
    const platformTabs = reactive({}); // { 'agentIdx-qIdx': 'twitter' | 'reddit' }

    // Get the current platform selection for a question
    const getPlatformTab = (agentIdx, qIdx) => {
      const key = `${agentIdx}-${qIdx}`;
      return platformTabs[key] || 'twitter';
    };

    // Set platform selection for a question
    const setPlatformTab = (agentIdx, qIdx, platform) => {
      const key = `${agentIdx}-${qIdx}`;
      platformTabs[key] = platform;
    };

    const toggleAnswer = (key) => {
      const newSet = new Set(expandedAnswers.value);
      if (newSet.has(key)) {
        newSet.delete(key);
      } else {
        newSet.add(key);
      }
      expandedAnswers.value = newSet;
    };

    const formatAnswer = (text, expanded) => {
      if (!text) return '';
      if (expanded || text.length <= 400) return text;
      return text.substring(0, 400) + '...';
    };

    // Check if it is platform default text
    const isDefaultText = (text) => {
      if (!text) return true;
      const t = text.trim();
      return (
        t === '(The platform did not receive a reply)' ||
        t === '(The platform did not receive a reply)' ||
        t === '[no reply]'
      );
    };

    // Try splitting answers by question number
    const splitAnswerByQuestions = (answerText, questionCount) => {
      if (!answerText || questionCount <= 0) return [answerText];
      if (isDefaultText(answerText)) return [''];

      // Two numbering formats are supported:
      // 1. "questionX" or "questionX:" (Western format, new backend format)
      // 2. "1. " or "\n1. " (number+point, old format compatible)
      let matches = [];
      let match;

      // Try first "questionX" Format
      const cnPattern = /(?:^|[\r\n]+)question(\d+)[:]\s*/g;
      while ((match = cnPattern.exec(answerText)) !== null) {
        matches.push({
          num: parseInt(match[1]),
          index: match.index,
          fullMatch: match[0],
        });
      }

      // If no match is found, fall back to "number." Format
      if (matches.length === 0) {
        const numPattern = /(?:^|[\r\n]+)(\d+)\.\s+/g;
        while ((match = numPattern.exec(answerText)) !== null) {
          matches.push({
            num: parseInt(match[1]),
            index: match.index,
            fullMatch: match[0],
          });
        }
      }

      // If no number is found or only one is found, return the whole
      if (matches.length <= 1) {
        const cleaned = answerText
          .replace(/^question\d+[:]\s*/, '')
          .replace(/^\d+\.\s+/, '')
          .trim();
        return [cleaned || answerText];
      }

      // Extract parts by number
      const parts = [];
      for (let i = 0; i < matches.length; i++) {
        const current = matches[i];
        const next = matches[i + 1];

        const startIdx = current.index + current.fullMatch.length;
        const endIdx = next ? next.index : answerText.length;

        let part = answerText.substring(startIdx, endIdx).trim();
        part = part.replace(/[\r\n]+$/, '').trim();
        parts.push(part);
      }

      if (parts.length > 0 && parts.some((p) => p)) {
        return parts;
      }

      return [answerText];
    };

    // Get the answer to a question
    const getAnswerForQuestion = (interview, qIdx, platform) => {
      const answer =
        platform === 'twitter'
          ? interview.twitterAnswer
          : interview.redditAnswer || interview.twitterAnswer;
      if (!answer || isDefaultText(answer)) return answer || '';

      const questionCount = interview.questions?.length || 1;
      const answers = splitAnswerByQuestions(answer, questionCount);

      // The split is successful and the index is valid
      if (answers.length > 1 && qIdx < answers.length) {
        return answers[qIdx] || '';
      }

      // Splitting failed: first question returns full answer, rest returns empty
      return qIdx === 0 ? answer : '';
    };

    // Check whether a question has dual-platform answers (filter default text)
    const hasMultiplePlatforms = (interview, qIdx) => {
      if (!interview.twitterAnswer || !interview.redditAnswer) return false;
      const twitterAnswer = getAnswerForQuestion(interview, qIdx, 'twitter');
      const redditAnswer = getAnswerForQuestion(interview, qIdx, 'reddit');
      // Both platforms have real answers (not default text) and different content
      return (
        !isDefaultText(twitterAnswer) &&
        !isDefaultText(redditAnswer) &&
        twitterAnswer !== redditAnswer
      );
    };

    return () =>
      h('div', { class: 'interview-display' }, [
        // Header Section
        h('div', { class: 'interview-header' }, [
          h('div', { class: 'header-main' }, [
            h('div', { class: 'header-title' }, 'Agent Interview'),
            h('div', { class: 'header-stats' }, [
              h('span', { class: 'stat-item' }, [
                h(
                  'span',
                  { class: 'stat-value' },
                  props.result.successCount || props.result.interviews.length
                ),
                h('span', { class: 'stat-label' }, 'Interviewed'),
              ]),
              props.result.totalCount > 0 &&
                h('span', { class: 'stat-divider' }, '/'),
              props.result.totalCount > 0 &&
                h('span', { class: 'stat-item' }, [
                  h('span', { class: 'stat-value' }, props.result.totalCount),
                  h('span', { class: 'stat-label' }, 'Total'),
                ]),
              props.resultLength && h('span', { class: 'stat-divider' }, '·'),
              props.resultLength &&
                h(
                  'span',
                  { class: 'stat-size' },
                  formatSize(props.resultLength)
                ),
            ]),
          ]),
          props.result.topic &&
            h('div', { class: 'header-topic' }, props.result.topic),
        ]),

        // Agent Selector Tabs
        props.result.interviews.length > 0 &&
          h(
            'div',
            { class: 'agent-tabs' },
            props.result.interviews.map((interview, i) =>
              h(
                'button',
                {
                  class: ['agent-tab', { active: activeIndex.value === i }],
                  key: i,
                  onClick: () => {
                    activeIndex.value = i;
                  },
                },
                [
                  h(
                    'span',
                    { class: 'tab-avatar' },
                    interview.name ? interview.name.charAt(0) : i + 1
                  ),
                  h(
                    'span',
                    { class: 'tab-name' },
                    interview.title || interview.name || `Agent ${i + 1}`
                  ),
                ]
              )
            )
          ),

        // Active Interview Detail
        props.result.interviews.length > 0 &&
          h('div', { class: 'interview-detail' }, [
            // Agent Profile Card
            h('div', { class: 'agent-profile' }, [
              h(
                'div',
                { class: 'profile-avatar' },
                props.result.interviews[activeIndex.value]?.name?.charAt(0) ||
                  'A'
              ),
              h('div', { class: 'profile-info' }, [
                h(
                  'div',
                  { class: 'profile-name' },
                  props.result.interviews[activeIndex.value]?.name || 'Agent'
                ),
                h(
                  'div',
                  { class: 'profile-role' },
                  props.result.interviews[activeIndex.value]?.role || ''
                ),
                props.result.interviews[activeIndex.value]?.bio &&
                  h(
                    'div',
                    { class: 'profile-bio' },
                    props.result.interviews[activeIndex.value].bio
                  ),
              ]),
            ]),

            // Selection Reason - Reason for selection
            props.result.interviews[activeIndex.value]?.selectionReason &&
              h('div', { class: 'selection-reason' }, [
                h('div', { class: 'reason-label' }, 'Reason for selection'),
                h(
                  'div',
                  { class: 'reason-content' },
                  props.result.interviews[activeIndex.value].selectionReason
                ),
              ]),

            // Q&A Conversation Thread - question and answer style
            h(
              'div',
              { class: 'qa-thread' },
              (props.result.interviews[activeIndex.value]?.questions?.length > 0
                ? props.result.interviews[activeIndex.value].questions
                : [
                    props.result.interviews[activeIndex.value]?.question ||
                      'No question available',
                  ]
              ).map((question, qIdx) => {
                const interview = props.result.interviews[activeIndex.value];
                const currentPlatform = getPlatformTab(activeIndex.value, qIdx);
                const answerText = getAnswerForQuestion(
                  interview,
                  qIdx,
                  currentPlatform
                );
                const hasDualPlatform = hasMultiplePlatforms(interview, qIdx);
                const expandKey = `${activeIndex.value}-${qIdx}`;
                const isExpanded = expandedAnswers.value.has(expandKey);
                const isDefault = isDefaultText(answerText);

                return h('div', { class: 'qa-pair', key: qIdx }, [
                  // Question Block
                  h('div', { class: 'qa-question' }, [
                    h('div', { class: 'qa-badge q-badge' }, `Q${qIdx + 1}`),
                    h('div', { class: 'qa-content' }, [
                      h('div', { class: 'qa-sender' }, 'Interviewer'),
                      h('div', { class: 'qa-text' }, question),
                    ]),
                  ]),

                  // Answer Block
                  answerText &&
                    h(
                      'div',
                      {
                        class: ['qa-answer', { 'answer-default': isDefault }],
                      },
                      [
                        h('div', { class: 'qa-badge a-badge' }, `A${qIdx + 1}`),
                        h('div', { class: 'qa-content' }, [
                          h('div', { class: 'qa-answer-header' }, [
                            h(
                              'div',
                              { class: 'qa-sender' },
                              interview?.name || 'Agent'
                            ),
                            // Dual platform switching button (only displayed when there is a real dual platform answer)
                            hasDualPlatform &&
                              h('div', { class: 'platform-switch' }, [
                                h(
                                  'button',
                                  {
                                    class: [
                                      'platform-btn',
                                      { active: currentPlatform === 'twitter' },
                                    ],
                                    onClick: (e) => {
                                      e.stopPropagation();
                                      setPlatformTab(
                                        activeIndex.value,
                                        qIdx,
                                        'twitter'
                                      );
                                    },
                                  },
                                  [
                                    h(
                                      'svg',
                                      {
                                        class: 'platform-icon',
                                        viewBox: '0 0 24 24',
                                        width: 12,
                                        height: 12,
                                        fill: 'none',
                                        stroke: 'currentColor',
                                        'stroke-width': 2,
                                      },
                                      [
                                        h('circle', {
                                          cx: '12',
                                          cy: '12',
                                          r: '10',
                                        }),
                                        h('line', {
                                          x1: '2',
                                          y1: '12',
                                          x2: '22',
                                          y2: '12',
                                        }),
                                        h('path', {
                                          d: 'M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z',
                                        }),
                                      ]
                                    ),
                                    h('span', {}, 'world1'),
                                  ]
                                ),
                                h(
                                  'button',
                                  {
                                    class: [
                                      'platform-btn',
                                      { active: currentPlatform === 'reddit' },
                                    ],
                                    onClick: (e) => {
                                      e.stopPropagation();
                                      setPlatformTab(
                                        activeIndex.value,
                                        qIdx,
                                        'reddit'
                                      );
                                    },
                                  },
                                  [
                                    h(
                                      'svg',
                                      {
                                        class: 'platform-icon',
                                        viewBox: '0 0 24 24',
                                        width: 12,
                                        height: 12,
                                        fill: 'none',
                                        stroke: 'currentColor',
                                        'stroke-width': 2,
                                      },
                                      [
                                        h('path', {
                                          d: 'M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z',
                                        }),
                                      ]
                                    ),
                                    h('span', {}, 'world2'),
                                  ]
                                ),
                              ]),
                          ]),
                          h('div', {
                            class: [
                              'qa-text',
                              'answer-text',
                              { 'default-text': isDefault },
                            ],
                            innerHTML: DOMPurify.sanitize(
                              isDefault
                                ? answerText
                                : formatAnswer(answerText, isExpanded)
                                    .replace(
                                      /\*\*(.+?)\*\*/g,
                                      '<strong>$1</strong>'
                                    )
                                    .replace(/\n/g, '<br>')
                            ),
                          }),
                          // Expand/Collapse Button(default text is not displayed)
                          !isDefault &&
                            answerText.length > 400 &&
                            h(
                              'button',
                              {
                                class: 'expand-answer-btn',
                                onClick: () => toggleAnswer(expandKey),
                              },
                              isExpanded ? 'Show Less' : 'Show More'
                            ),
                        ]),
                      ]
                    ),
                ]);
              })
            ),

            // Key Quotes Section
            props.result.interviews[activeIndex.value]?.quotes?.length > 0 &&
              h('div', { class: 'quotes-section' }, [
                h('div', { class: 'quotes-header' }, 'Key Quotes'),
                h(
                  'div',
                  { class: 'quotes-list' },
                  (props.result.interviews[activeIndex.value].quotes.length <= 3
                    ? props.result.interviews[activeIndex.value].quotes
                    : props.result.interviews[activeIndex.value].quotes.filter(
                        (_, idx) => idx < 3
                      )
                  ).map((quote, qi) => {
                    const cleanedQuote = cleanQuoteText(quote);
                    const displayQuote =
                      cleanedQuote.length > 200
                        ? cleanedQuote.substring(0, 200) + '...'
                        : cleanedQuote;
                    return h('blockquote', {
                      key: qi,
                      class: 'quote-item',
                      innerHTML: DOMPurify.sanitize(
                        renderMarkdown(displayQuote)
                      ),
                    });
                  })
                ),
              ]),
          ]),

        // Summary Section (Collapsible)
        props.result.summary &&
          h('div', { class: 'summary-section' }, [
            h('div', { class: 'summary-header' }, 'Interview Summary'),
            h('div', {
              class: 'summary-content',
              innerHTML: DOMPurify.sanitize(
                renderMarkdown(
                  props.result.summary.length > 500
                    ? props.result.summary.substring(0, 500) + '...'
                    : props.result.summary
                )
              ),
            }),
          ]),
      ]);
  },
};

// Quick Search Display Component - Enhanced with full data rendering
const QuickSearchDisplay = {
  props: ['result', 'resultLength'],
  setup(props) {
    const activeTab = ref('facts'); // 'facts', 'edges', 'nodes'
    const expandedFacts = ref(false);
    const INITIAL_SHOW_COUNT = 5;

    // Check if there are edges or nodes to show tabs
    const hasEdges = computed(
      () => props.result.edges && props.result.edges.length > 0
    );
    const hasNodes = computed(
      () => props.result.nodes && props.result.nodes.length > 0
    );
    const showTabs = computed(() => hasEdges.value || hasNodes.value);

    // Format result size for display
    const formatSize = (length) => {
      if (!length) return '';
      if (length >= 1000) {
        return `${(length / 1000).toFixed(1)}k chars`;
      }
      return `${length} chars`;
    };

    return () =>
      h('div', { class: 'quick-search-display' }, [
        // Header Section
        h('div', { class: 'quicksearch-header' }, [
          h('div', { class: 'header-main' }, [
            h('div', { class: 'header-title' }, 'Quick Search'),
            h('div', { class: 'header-stats' }, [
              h('span', { class: 'stat-item' }, [
                h(
                  'span',
                  { class: 'stat-value' },
                  props.result.count || props.result.facts.length
                ),
                h('span', { class: 'stat-label' }, 'Results'),
              ]),
              props.resultLength && h('span', { class: 'stat-divider' }, '·'),
              props.resultLength &&
                h(
                  'span',
                  { class: 'stat-size' },
                  formatSize(props.resultLength)
                ),
            ]),
          ]),
          props.result.query &&
            h('div', { class: 'header-query' }, [
              h('span', { class: 'query-label' }, 'search: '),
              h('span', { class: 'query-text' }, props.result.query),
            ]),
        ]),

        // Tab Navigation (only show if there are edges or nodes)
        showTabs.value &&
          h('div', { class: 'quicksearch-tabs' }, [
            h(
              'button',
              {
                class: [
                  'quicksearch-tab',
                  { active: activeTab.value === 'facts' },
                ],
                onClick: () => {
                  activeTab.value = 'facts';
                },
              },
              [
                h(
                  'span',
                  { class: 'tab-label' },
                  `fact (${props.result.facts.length})`
                ),
              ]
            ),
            hasEdges.value &&
              h(
                'button',
                {
                  class: [
                    'quicksearch-tab',
                    { active: activeTab.value === 'edges' },
                  ],
                  onClick: () => {
                    activeTab.value = 'edges';
                  },
                },
                [
                  h(
                    'span',
                    { class: 'tab-label' },
                    `relation (${props.result.edges.length})`
                  ),
                ]
              ),
            hasNodes.value &&
              h(
                'button',
                {
                  class: [
                    'quicksearch-tab',
                    { active: activeTab.value === 'nodes' },
                  ],
                  onClick: () => {
                    activeTab.value = 'nodes';
                  },
                },
                [
                  h(
                    'span',
                    { class: 'tab-label' },
                    `node (${props.result.nodes.length})`
                  ),
                ]
              ),
          ]),

        // Content Area
        h(
          'div',
          { class: ['quicksearch-content', { 'no-tabs': !showTabs.value }] },
          [
            // Facts (always show if no tabs, or when facts tab is active)
            (!showTabs.value || activeTab.value === 'facts') &&
              h('div', { class: 'facts-panel' }, [
                !showTabs.value &&
                  h('div', { class: 'panel-header' }, [
                    h('span', { class: 'panel-title' }, 'Search results'),
                    h(
                      'span',
                      { class: 'panel-count' },
                      `common ${props.result.facts.length} strip`
                    ),
                  ]),
                props.result.facts.length > 0
                  ? h(
                      'div',
                      { class: 'facts-list' },
                      (expandedFacts.value ||
                      props.result.facts.length <= INITIAL_SHOW_COUNT
                        ? props.result.facts
                        : props.result.facts.filter(
                            (_, idx) => idx < INITIAL_SHOW_COUNT
                          )
                      ).map((fact, i) =>
                        h('div', { class: 'fact-item', key: i }, [
                          h('span', { class: 'fact-number' }, i + 1),
                          h('div', { class: 'fact-content' }, fact),
                        ])
                      )
                    )
                  : h(
                      'div',
                      { class: 'empty-state' },
                      'No relevant results found'
                    ),
                props.result.facts.length > INITIAL_SHOW_COUNT &&
                  h(
                    'button',
                    {
                      class: 'expand-btn',
                      onClick: () => {
                        expandedFacts.value = !expandedFacts.value;
                      },
                    },
                    expandedFacts.value
                      ? `close ▲`
                      : `Expand all ${props.result.facts.length} strip ▼`
                  ),
              ]),

            // Edges Tab
            activeTab.value === 'edges' &&
              hasEdges.value &&
              h('div', { class: 'edges-panel' }, [
                h('div', { class: 'panel-header' }, [
                  h('span', { class: 'panel-title' }, 'Related relationships'),
                  h(
                    'span',
                    { class: 'panel-count' },
                    `common ${props.result.edges.length} strip`
                  ),
                ]),
                h(
                  'div',
                  { class: 'edges-list' },
                  props.result.edges.map((edge, i) =>
                    h('div', { class: 'edge-item', key: i }, [
                      h('span', { class: 'edge-source' }, edge.source),
                      h('span', { class: 'edge-arrow' }, [
                        h('span', { class: 'edge-line' }),
                        h('span', { class: 'edge-label' }, edge.relation),
                        h('span', { class: 'edge-line' }),
                      ]),
                      h('span', { class: 'edge-target' }, edge.target),
                    ])
                  )
                ),
              ]),

            // Nodes Tab
            activeTab.value === 'nodes' &&
              hasNodes.value &&
              h('div', { class: 'nodes-panel' }, [
                h('div', { class: 'panel-header' }, [
                  h('span', { class: 'panel-title' }, 'Related nodes'),
                  h(
                    'span',
                    { class: 'panel-count' },
                    `common ${props.result.nodes.length} indivual`
                  ),
                ]),
                h(
                  'div',
                  { class: 'nodes-grid' },
                  props.result.nodes.map((node, i) =>
                    h('div', { class: 'node-tag', key: i }, [
                      h('span', { class: 'node-name' }, node.name),
                      node.type && h('span', { class: 'node-type' }, node.type),
                    ])
                  )
                ),
              ]),
          ]
        ),
      ]);
  },
};

// Computed
const statusClass = computed(() => {
  if (isComplete.value) return 'completed';
  if (agentLogs.value.length > 0) return 'processing';
  return 'pending';
});

const statusText = computed(() => {
  if (isComplete.value) return 'Completed';
  if (agentLogs.value.length > 0) return 'Generating...';
  return 'Waiting';
});

const totalSections = computed(() => {
  return reportOutline.value?.sections?.length || 0;
});

const completedSections = computed(() => {
  return Object.keys(generatedSections.value).length;
});

const agentLogMetrics = computed(() => {
  let count = 0;
  let planningDone = false;
  let planningStarted = false;

  for (let i = 0; i < agentLogs.value.length; i++) {
    const action = agentLogs.value[i].action;
    if (action === 'tool_call') count++;
    if (action === 'planning_complete') planningDone = true;
    if (action === 'planning_start' || action === 'report_start')
      planningStarted = true;
  }

  return {
    totalToolCalls: count,
    isPlanningDone: planningDone,
    isPlanningStarted: planningStarted,
  };
});

const totalToolCalls = computed(() => agentLogMetrics.value.totalToolCalls);

const formatElapsedTime = computed(() => {
  if (!startTime.value) return '0s';
  const lastLog = agentLogs.value[agentLogs.value.length - 1];
  const elapsed = lastLog?.elapsed_seconds || 0;
  if (elapsed < 60) return `${Math.round(elapsed)}s`;
  const mins = Math.floor(elapsed / 60);
  const secs = Math.round(elapsed % 60);
  return `${mins}m ${secs}s`;
});

const displayLogs = computed(() => {
  return agentLogs.value;
});

// Workflow steps overview (status-based, no nested cards)
const activeSectionIndex = computed(() => {
  if (isComplete.value) return null;
  if (currentSectionIndex.value) return currentSectionIndex.value;
  if (totalSections.value > 0 && completedSections.value < totalSections.value)
    return completedSections.value + 1;
  return null;
});

// ⚡ Optimization: Consolidated totalToolCalls, isPlanningDone, and isPlanningStarted into agentLogMetrics
// to prevent O(3N) iteration overhead on large arrays.
const isPlanningDone = computed(() => {
  if (reportOutline.value?.sections?.length) return true;
  return agentLogMetrics.value.isPlanningDone;
});

const isPlanningStarted = computed(
  () => agentLogMetrics.value.isPlanningStarted
);

const isFinalizing = computed(() => {
  return (
    !isComplete.value &&
    isPlanningDone.value &&
    totalSections.value > 0 &&
    completedSections.value >= totalSections.value
  );
});

// Currently active step (for top display)
const activeStep = computed(() => {
  const steps = workflowSteps.value;
  // find current active steps
  const active = steps.find((s) => s.status === 'active');
  if (active) return active;

  // if not active, return the last done steps
  const doneSteps = steps.filter((s) => s.status === 'done');
  if (doneSteps.length > 0) return doneSteps[doneSteps.length - 1];

  // Otherwise return to the first step
  return (
    steps[0] || {
      noLabel: '--',
      title: 'Waiting to begin',
      status: 'todo',
      meta: '',
    }
  );
});

const workflowSteps = computed(() => {
  const steps = [];

  // Planning / Outline
  const planningStatus = isPlanningDone.value
    ? 'done'
    : isPlanningStarted.value
      ? 'active'
      : 'todo';
  steps.push({
    key: 'planning',
    noLabel: 'PL',
    title: 'Planning / Outline',
    status: planningStatus,
    meta: planningStatus === 'active' ? 'IN PROGRESS' : '',
  });

  // Sections (if outline exists)
  const sections = reportOutline.value?.sections || [];
  sections.forEach((section, i) => {
    const idx = i + 1;
    const status =
      isComplete.value || !!generatedSections.value[idx]
        ? 'done'
        : activeSectionIndex.value === idx
          ? 'active'
          : 'todo';

    steps.push({
      key: `section-${idx}`,
      noLabel: String(idx).padStart(2, '0'),
      title: section.title,
      status,
      meta: status === 'active' ? 'IN PROGRESS' : '',
    });
  });

  // Complete
  const completeStatus = isComplete.value
    ? 'done'
    : isFinalizing.value
      ? 'active'
      : 'todo';
  steps.push({
    key: 'complete',
    noLabel: 'OK',
    title: 'Complete',
    status: completeStatus,
    meta: completeStatus === 'active' ? 'FINALIZING' : '',
  });

  return steps;
});

// Methods
const addLog = (msg) => {
  emit('add-log', msg);
};

const isSectionCompleted = (sectionIndex) => {
  return !!generatedSections.value[sectionIndex];
};

const formatTime = (timestamp) => {
  if (!timestamp) return '';
  try {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  } catch {
    return '';
  }
};

const formatParams = (params) => {
  if (!params) return '';
  try {
    return JSON.stringify(params, null, 2);
  } catch {
    return String(params);
  }
};

const formatResultSize = (length) => {
  if (!length) return '';
  if (length < 1000) return `${length} chars`;
  return `${(length / 1000).toFixed(1)}k chars`;
};

const truncateText = (text, maxLen) => {
  if (!text) return '';
  if (text.length <= maxLen) return text;
  return text.substring(0, maxLen) + '...';
};

const renderer = new marked.Renderer();

renderer.heading = function (obj) {
  const text = obj.tokens ? obj.tokens.map((t) => t.raw).join('') : obj.text;
  const level = obj.depth;
  return `<h${level} class="md-h${level}">${text}</h${level}>`;
};

renderer.paragraph = function (obj) {
  const text = obj.tokens ? marked.parser(obj.tokens) : obj.text;
  return `<p class="md-p">${text}</p>`;
};

renderer.list = function (obj) {
  const body = obj.items ? marked.parser(obj.items) : obj.body;
  const ordered = obj.ordered;
  const start = obj.start;
  const type = ordered ? 'ol' : 'ul';
  const startAttr = ordered && start !== 1 ? ` start="${start}"` : '';
  return `<${type} class="md-${type}"${startAttr}>
${body}</${type}>
`;
};

renderer.listitem = function (obj) {
  const text = obj.tokens ? marked.parser(obj.tokens) : obj.text;
  return `<li class="md-li">${text}</li>
`;
};

renderer.blockquote = function (obj) {
  const quote = obj.tokens ? marked.parser(obj.tokens) : obj.text;
  return `<blockquote class="md-quote">
${quote}</blockquote>
`;
};

renderer.hr = function () {
  return '<hr class="md-hr">\n';
};

renderer.code = function (obj) {
  const code = obj.text;
  return `<pre class="code-block"><code>${code}</code></pre>`;
};

renderer.codespan = function (obj) {
  return `<code class="inline-code">${obj.text}</code>`;
};

marked.use({ renderer });

const renderMarkdown = (content) => {
  if (!content) return '';

  // Remove the secondary title at the beginning (## xxx), because the chapter title has been displayed in the outer layer
  let processedContent = content.replace(/^\s*##\s+[^\r\n]*(?:\r?\n)*/, '');

  try {
    const rawHtml = marked.parse(processedContent, { async: false });

    // Fallback: replace md-li with md-oli inside md-ol
    let html = rawHtml.replace(
      /<ol class="md-ol">([\s\S]*?)<\/ol>/g,
      (match, p1) => {
        return (
          '<ol class="md-ol">' +
          p1.replace(/class="md-li"/g, 'class="md-oli"') +
          '</ol>'
        );
      }
    );

    return html;
  } catch (e) {
    console.error('Error parsing markdown:', e);
    return processedContent;
  }
};

const getTimelineItemClass = (log, idx, total) => {
  const isLatest = idx === total - 1 && !isComplete.value;
  const isMilestone =
    log.action === 'section_complete' || log.action === 'report_complete';
  return {
    'node--active': isLatest,
    'node--done': !isLatest && isMilestone,
    'node--muted': !isLatest && !isMilestone,
    'node--tool': log.action === 'tool_call' || log.action === 'tool_result',
  };
};

const getConnectorClass = (log, idx, total) => {
  const isLatest = idx === total - 1 && !isComplete.value;
  if (isLatest) return 'dot-active';
  if (log.action === 'section_complete' || log.action === 'report_complete')
    return 'dot-done';
  return 'dot-muted';
};

const getActionLabel = (action) => {
  const labels = {
    report_start: 'Report Started',
    planning_start: 'Planning',
    planning_complete: 'Plan Complete',
    section_start: 'Section Start',
    section_content: 'Content Ready',
    section_complete: 'Section Done',
    tool_call: 'Tool Call',
    tool_result: 'Tool Result',
    llm_response: 'LLM Response',
    report_complete: 'Complete',
  };
  return labels[action] || action;
};

const getLogLevelClass = (log) => {
  if (log.includes('ERROR') || log.includes('mistake')) return 'error';
  if (log.includes('WARNING') || log.includes('warn')) return 'warning';
  // INFO Use default colors and don't mark them as success
  return '';
};

// Polling
let agentLogTimer = null;
let consoleLogTimer = null;

const fetchAgentLog = async () => {
  if (!props.reportId) return;

  try {
    const res = await getAgentLog(props.reportId, agentLogLine.value);

    if (res.success && res.data) {
      const newLogs = res.data.logs || [];

      if (newLogs.length > 0) {
        // Optimization: O(1) bulk append of new logs to avoid O(N^2) Reactivity overhead
        agentLogs.value.push(...newLogs);
        if (agentLogs.value.length > 5000) {
          agentLogs.value.splice(0, agentLogs.value.length - 5000);
        }
        triggerRef(agentLogs);

        newLogs.forEach((log) => {
          if (log.action === 'planning_complete' && log.details?.outline) {
            reportOutline.value = log.details.outline;
          }

          if (log.action === 'section_start') {
            currentSectionIndex.value = log.section_index;
          }

          // section_complete - Chapter generation completed
          if (log.action === 'section_complete') {
            if (log.details?.content) {
              generatedSections.value[log.section_index] = log.details.content;
              // Automatically expand newly generated chapters
              expandedContent.value.add(log.section_index - 1);
              currentSectionIndex.value = null;
            }
          }

          if (log.action === 'report_complete') {
            isComplete.value = true;
            currentSectionIndex.value = null; // Make sure to clear loading state
            emit('update-status', 'completed');
            stopPolling();
            // The scrolling logic is unified after the loop ends nextTick medium processing
          }

          if (log.action === 'report_start') {
            startTime.value = new Date(log.timestamp);
          }
        });

        agentLogLine.value = res.data.from_line + newLogs.length;

        nextTick(() => {
          if (rightPanel.value) {
            // If the task is completed, scroll to the top; otherwise scroll to the bottom to follow the latest log
            if (isComplete.value) {
              rightPanel.value.scrollTop = 0;
            } else {
              rightPanel.value.scrollTop = rightPanel.value.scrollHeight;
            }
          }
        });
      }
    }
  } catch (err) {
    console.warn('Failed to fetch agent log:', err);
  }
};

// Extract final answer content - from LLM response Extract chapter content from
const extractFinalContent = (response) => {
  if (!response) return null;

  // Try to extract <final_answer> content within tags
  const finalAnswerTagMatch = response.match(
    /<final_answer>([\s\S]*?)<\/final_answer>/
  );
  if (finalAnswerTagMatch) {
    return finalAnswerTagMatch[1].trim();
  }

  // try to find Final Answer: The following content (supports multiple formats)
  // Format1: Final Answer:\n\ncontent
  // Format2: Final Answer: content
  const finalAnswerMatch = response.match(/Final\s*Answer:\s*\n*([\s\S]*)$/i);
  if (finalAnswerMatch) {
    return finalAnswerMatch[1].trim();
  }

  // try to find final answer: What follows
  const englishFinalMatch = response.match(/final answer[:]\s*\n*([\s\S]*)$/i);
  if (englishFinalMatch) {
    return englishFinalMatch[1].trim();
  }

  // If with ## or # or > In the beginning, it may be direct markdown content
  const trimmedResponse = response.trim();
  if (trimmedResponse.match(/^[#>]/)) {
    return trimmedResponse;
  }

  // If the content is long and containsmarkdownformat, try to remove the thought process and return
  if (
    response.length > 300 &&
    (response.includes('**') || response.includes('>'))
  ) {
    // Remove Thought: Thought process at the beginning
    const thoughtMatch = response.match(/^Thought:[\s\S]*?(?=\n\n[^T]|\n\n$)/i);
    if (thoughtMatch) {
      const afterThought = response.substring(thoughtMatch[0].length).trim();
      if (afterThought.length > 100) {
        return afterThought;
      }
    }
  }

  return null;
};

const fetchConsoleLog = async () => {
  if (!props.reportId) return;

  try {
    const res = await getConsoleLog(props.reportId, consoleLogLine.value);

    if (res.success && res.data) {
      const newLogs = res.data.logs || [];

      if (newLogs.length > 0) {
        // Console logs optimization
        consoleLogs.value.push(...newLogs);
        if (consoleLogs.value.length > 5000) {
          consoleLogs.value.splice(0, consoleLogs.value.length - 5000);
        }
        triggerRef(consoleLogs);
        consoleLogLine.value = res.data.from_line + newLogs.length;

        nextTick(() => {
          if (logContent.value) {
            logContent.value.scrollTop = logContent.value.scrollHeight;
          }
        });
      }
    }
  } catch (err) {
    console.warn('Failed to fetch console log:', err);
  }
};

const startPolling = () => {
  if (agentLogTimer || consoleLogTimer) return;

  fetchAgentLog();
  fetchConsoleLog();

  agentLogTimer = setInterval(fetchAgentLog, 2000);
  consoleLogTimer = setInterval(fetchConsoleLog, 1500);
};

const stopPolling = () => {
  if (agentLogTimer) {
    clearInterval(agentLogTimer);
    agentLogTimer = null;
  }
  if (consoleLogTimer) {
    clearInterval(consoleLogTimer);
    consoleLogTimer = null;
  }
};

// Lifecycle
onMounted(() => {
  console.log(toggleSectionContent);
  console.log(extractFinalContent);
  if (props.reportId) {
    addLog(`Report Agent initialized: ${props.reportId}`);
    startPolling();
  }
});

onUnmounted(() => {
  stopPolling();
});

watch(
  () => props.reportId,
  (newId) => {
    if (newId) {
      agentLogs.value = [];
      triggerRef(agentLogs);
      consoleLogs.value = [];
      triggerRef(consoleLogs);
      agentLogLine.value = 0;
      consoleLogLine.value = 0;
      reportOutline.value = null;
      currentSectionIndex.value = null;
      generatedSections.value = {};
      expandedContent.value = new Set();
      expandedLogs.value = new Set();
      collapsedSections.value = new Set();
      isComplete.value = false;
      startTime.value = null;

      startPolling();
    }
  },
  { immediate: true }
);
</script>

<style scoped>
.report-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #f8f9fa;
  font-family: 'Space Grotesk', system-ui, sans-serif;
  overflow: hidden;
}

/* Main Split Layout */
.main-split-layout {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* Panel Headers */
.panel-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 20px;
  background-color: var(--bg-primary);
  border-bottom: 1px solid #e5e7eb;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  position: sticky;
  top: 0;
  z-index: 10;
}

.header-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #1f2937;
  box-shadow: 0 0 0 3px rgba(31, 41, 55, 0.15);
  margin-right: 10px;
  flex-shrink: 0;
  animation: pulse-dot 1.5s ease-in-out infinite;
}

@keyframes pulse-dot {
  0%,
  100% {
    box-shadow: 0 0 0 3px rgba(31, 41, 55, 0.15);
  }
  50% {
    box-shadow: 0 0 0 5px rgba(31, 41, 55, 0.1);
  }
}

.header-index {
  font-size: 12px;
  font-weight: 600;
  color: #9ca3af;
  margin-right: 10px;
  flex-shrink: 0;
}

.header-title {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  text-transform: none;
  letter-spacing: 0;
}

.header-meta {
  margin-left: auto;
  font-size: 10px;
  font-weight: 600;
  color: #6b7280;
  flex-shrink: 0;
}

/* Panel header status variants */
.panel-header--active {
  background-color: var(--bg-secondary);
  border-color: #1f2937;
}

.panel-header--active .header-index {
  color: #1f2937;
}

.panel-header--active .header-title {
  color: #1f2937;
}

.panel-header--active .header-meta {
  color: #1f2937;
}

.panel-header--done {
  background: #f9fafb;
}

.panel-header--done .header-index {
  color: #10b981;
}

.panel-header--todo .header-index,
.panel-header--todo .header-title {
  color: #9ca3af;
}

/* Left Panel - Report Style */
.left-panel.report-style {
  width: 45%;
  min-width: 450px;
  background-color: var(--bg-primary);
  border-right: 1px solid #e5e7eb;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  padding: 30px 50px 60px 50px;
}

.left-panel::-webkit-scrollbar {
  width: 6px;
}

.left-panel::-webkit-scrollbar-track {
  background: transparent;
}

.left-panel::-webkit-scrollbar-thumb {
  background: transparent;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.left-panel:hover::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.15);
}

.left-panel::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.25);
}

/* Report Header */
.report-content-wrapper {
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
}

.report-header-block {
  margin-bottom: 30px;
}

.report-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.report-tag {
  background-color: var(--bg-secondary);
  color: var(--text-primary);
  font-size: 11px;
  font-weight: 700;
  padding: 4px 8px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.report-id {
  font-size: 11px;
  color: #9ca3af;
  font-weight: 500;
  letter-spacing: 0.02em;
}

.main-title {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 36px;
  font-weight: 700;
  color: #111827;
  line-height: 1.2;
  margin: 0 0 16px 0;
  letter-spacing: -0.02em;
}

.sub-title {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 16px;
  color: #6b7280;
  font-style: italic;
  line-height: 1.6;
  margin: 0 0 30px 0;
  font-weight: 400;
}

.header-divider {
  height: 1px;
  background: #e5e7eb;
  width: 100%;
}

/* Sections List */
.sections-list {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.report-section-item {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-header-row {
  display: flex;
  align-items: baseline;
  gap: 12px;
  transition: background-color 0.2s ease;
  padding: 8px 12px;
  margin: -8px -12px;
  border-radius: 8px;
}

.section-header-row.clickable {
  cursor: pointer;
}

.section-header-row.clickable:hover {
  background-color: #f9fafb;
}

.collapse-icon {
  margin-left: auto;
  color: #9ca3af;
  transition: transform 0.3s ease;
  flex-shrink: 0;
  align-self: center;
}

.collapse-icon.is-collapsed {
  transform: rotate(-90deg);
}

.section-number {
  font-family: 'JetBrains Mono', monospace;
  font-size: 16px;
  color: #9ca3af; /* Dark gray, does not change with status */
  font-weight: 500;
}

.section-title {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 24px;
  font-weight: 600;
  color: #111827;
  margin: 0;
  transition: color 0.3s ease;
}

/* States */
.report-section-item.is-pending .section-title {
  color: #d1d5db;
}

.report-section-item.is-active .section-title,
.report-section-item.is-completed .section-title {
  color: #111827;
}

.section-body {
  padding-left: 28px;
  overflow: hidden;
}

/* Generated Content */
.generated-content {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 14px;
  line-height: 1.8;
  color: #374151;
}

.generated-content :deep(p) {
  margin-bottom: 1em;
}

.generated-content :deep(.md-h2),
.generated-content :deep(.md-h3),
.generated-content :deep(.md-h4) {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  color: #111827;
  margin-top: 1.5em;
  margin-bottom: 0.8em;
  font-weight: 700;
}

.generated-content :deep(.md-h2) {
  font-size: 20px;
  border-bottom: 1px solid #f3f4f6;
  padding-bottom: 8px;
}
.generated-content :deep(.md-h3) {
  font-size: 18px;
}
.generated-content :deep(.md-h4) {
  font-size: 16px;
}

.generated-content :deep(.md-ul),
.generated-content :deep(.md-ol) {
  padding-left: 24px;
  margin: 12px 0;
}

.generated-content :deep(.md-li),
.generated-content :deep(.md-oli) {
  margin: 6px 0;
}

.generated-content :deep(.md-quote) {
  border-left: 3px solid #e5e7eb;
  padding-left: 16px;
  margin: 1.5em 0;
  color: #6b7280;
  font-style: italic;
  font-family: 'Space Grotesk', system-ui, sans-serif;
}

.generated-content :deep(.code-block) {
  background: #f9fafb;
  padding: 12px;
  border-radius: 6px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  overflow-x: auto;
  margin: 1em 0;
  border: 1px solid #e5e7eb;
}

.generated-content :deep(strong) {
  font-weight: 600;
  color: #111827;
}

/* Loading State */
.loading-state {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #6b7280;
  font-size: 14px;
  margin-top: 4px;
}

.loading-icon {
  width: 18px;
  height: 18px;
  animation: spin 1s linear infinite;
  display: flex;
  align-items: center;
  justify-content: center;
}

.loading-text {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 15px;
  color: #4b5563;
}

.cursor-blink {
  display: inline-block;
  width: 8px;
  height: 14px;
  background: #8b5cf6;
  opacity: 0.5;
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  0%,
  100% {
    opacity: 0.5;
  }
  50% {
    opacity: 0;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Content Styles Override for this view */
.generated-content :deep(.md-h2) {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 18px;
  margin-top: 0;
}

/* Slide Content Transition */
.slide-content-enter-active {
  transition: opacity 0.3s ease-out;
}

.slide-content-leave-active {
  transition: opacity 0.2s ease-in;
}

.slide-content-enter-from,
.slide-content-leave-to {
  opacity: 0;
}

.slide-content-enter-to,
.slide-content-leave-from {
  opacity: 1;
}

/* Waiting State */
.waiting-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 20px;
  padding: 40px;
  color: #9ca3af;
}

.waiting-animation {
  position: relative;
  width: 48px;
  height: 48px;
}

.waiting-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 2px solid #e5e7eb;
  border-radius: 50%;
  animation: ripple 2s cubic-bezier(0.4, 0, 0.2, 1) infinite;
}

.waiting-ring:nth-child(2) {
  animation-delay: 0.4s;
}

.waiting-ring:nth-child(3) {
  animation-delay: 0.8s;
}

@keyframes ripple {
  0% {
    transform: scale(0.5);
    opacity: 1;
  }
  100% {
    transform: scale(2);
    opacity: 0;
  }
}

.waiting-text {
  font-size: 14px;
}

/* Right Panel */
.right-panel {
  flex: 1;
  background-color: var(--bg-primary);
  overflow-y: auto;
  display: flex;
  flex-direction: column;

  /* Functional palette (low saturation, status-based) */
  --wf-border: #e5e7eb;
  --wf-divider: #f3f4f6;

  --wf-active-bg: #fafafa;
  --wf-active-border: #1f2937;
  --wf-active-dot: #1f2937;
  --wf-active-text: #1f2937;

  --wf-done-bg: #f9fafb;
  --wf-done-border: #e5e7eb;
  --wf-done-dot: #10b981;

  --wf-muted-dot: #d1d5db;
  --wf-todo-text: #9ca3af;
}

.right-panel::-webkit-scrollbar {
  width: 6px;
}

.right-panel::-webkit-scrollbar-track {
  background: transparent;
}

.right-panel::-webkit-scrollbar-thumb {
  background: transparent;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.right-panel:hover::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.15);
}

.right-panel::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.25);
}

.mono {
  font-family: 'JetBrains Mono', monospace;
}

/* Workflow Overview */
.workflow-overview {
  padding: 16px 20px 0 20px;
}

.workflow-metrics {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.metric {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
}

.metric-right {
  margin-left: auto;
}

.metric-label {
  font-size: 11px;
  font-weight: 600;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.metric-value {
  font-size: 12px;
  color: #374151;
}

.metric-pill {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--wf-border);
  background: #f9fafb;
  color: #6b7280;
}

.metric-pill.pill--processing {
  background: var(--wf-active-bg);
  border-color: var(--wf-active-border);
  color: var(--wf-active-text);
}

.metric-pill.pill--completed {
  background: #ecfdf5;
  border-color: #a7f3d0;
  color: #065f46;
}

.metric-pill.pill--pending {
  background: transparent;
  border-style: dashed;
  color: #6b7280;
}

.workflow-steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-bottom: 10px;
}

.wf-step {
  display: grid;
  grid-template-columns: 24px 1fr;
  gap: 12px;
  padding: 10px 12px;
  border: 1px solid var(--wf-divider);
  border-radius: 8px;
  background-color: var(--bg-primary);
}

.wf-step--active {
  background: var(--wf-active-bg);
  border-color: var(--wf-active-border);
}

.wf-step--done {
  background: var(--wf-done-bg);
  border-color: var(--wf-done-border);
}

.wf-step--todo {
  background: transparent;
  border-color: var(--wf-border);
  border-style: dashed;
}

.wf-step-connector {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 24px;
  flex-shrink: 0;
}

.wf-step-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--wf-muted-dot);
  border: 2px solid #ffffff;
  z-index: 1;
}

.wf-step-line {
  width: 2px;
  flex: 1;
  background: var(--wf-divider);
  margin-top: -2px;
}

.wf-step--active .wf-step-dot {
  background: var(--wf-active-dot);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.wf-step--done .wf-step-dot {
  background: var(--wf-done-dot);
}

.wf-step-title-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  min-width: 0;
}

.wf-step-index {
  font-size: 11px;
  font-weight: 700;
  color: #9ca3af;
  letter-spacing: 0.02em;
  flex-shrink: 0;
}

.wf-step-title {
  font-family: 'Space Grotesk', system-ui, sans-serif;
  font-size: 13px;
  font-weight: 600;
  color: #111827;
  line-height: 1.35;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.wf-step-meta {
  margin-left: auto;
  font-size: 10px;
  font-weight: 700;
  color: var(--wf-active-text);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  flex-shrink: 0;
}

.wf-step--todo .wf-step-title,
.wf-step--todo .wf-step-index {
  color: var(--wf-todo-text);
}

.workflow-divider {
  height: 1px;
  background: var(--wf-divider);
  margin: 14px 0 0 0;
}

/* Workflow Timeline */
.workflow-timeline {
  padding: 14px 20px 24px;
  flex: 1;
}

.timeline-item {
  display: grid;
  grid-template-columns: 24px 1fr;
  gap: 12px;
  padding: 10px 12px;
  margin-bottom: 10px;
  border: 1px solid var(--wf-divider);
  border-radius: 8px;
  background-color: var(--bg-primary);
  transition:
    background-color 0.15s ease,
    border-color 0.15s ease;
}

.timeline-item:hover {
  background: #f9fafb;
  border-color: var(--wf-border);
}

.timeline-item.node--active {
  background: var(--wf-active-bg);
  border-color: var(--wf-active-border);
}

.timeline-item.node--active:hover {
  background: var(--wf-active-bg);
  border-color: var(--wf-active-border);
}

.timeline-item.node--done {
  background: var(--wf-done-bg);
  border-color: var(--wf-done-border);
}

.timeline-item.node--done:hover {
  background: var(--wf-done-bg);
  border-color: var(--wf-done-border);
}

.timeline-connector {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 24px;
  flex-shrink: 0;
}

.connector-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--wf-muted-dot);
  border: 2px solid #ffffff;
  z-index: 1;
}

.connector-line {
  width: 2px;
  flex: 1;
  background: var(--wf-divider);
  margin-top: -2px;
}

/* Connector dot: status only */
.dot-active {
  background: var(--wf-active-dot);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.dot-done {
  background: var(--wf-done-dot);
}

.dot-muted {
  background: var(--wf-muted-dot);
}

.timeline-content {
  min-width: 0;
  background: transparent;
  border: none;
  border-radius: 0;
  padding: 0;
  margin: 0;
  transition: none;
}

.timeline-content:hover {
  box-shadow: none;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.action-label {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.action-time {
  font-size: 11px;
  color: #9ca3af;
  font-family: 'JetBrains Mono', monospace;
}

.timeline-body {
  font-size: 13px;
  color: #4b5563;
}

.timeline-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #f3f4f6;
}

.elapsed-time {
  flex-shrink: 0;
}

.footer-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.elapsed-badge {
  font-size: 11px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 2px 8px;
  border-radius: 10px;
  font-family: 'JetBrains Mono', monospace;
}

/* Timeline Body Elements */
.info-row {
  display: flex;
  gap: 8px;
  margin-bottom: 6px;
}

.info-key {
  font-size: 11px;
  color: #9ca3af;
  min-width: 80px;
}

.info-val {
  color: #374151;
}

.status-message {
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 13px;
  border: 1px solid transparent;
}

.status-message.planning {
  background: var(--wf-active-bg);
  border-color: var(--wf-active-border);
  color: var(--wf-active-text);
}

.status-message.success {
  background: #ecfdf5;
  border-color: #a7f3d0;
  color: #065f46;
}

.outline-badge {
  display: inline-block;
  margin-top: 8px;
  padding: 4px 10px;
  background: #f9fafb;
  color: #6b7280;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.section-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: #f9fafb;
  border: 1px solid var(--wf-border);
  border-radius: 6px;
}

.section-tag.content-SYSTEM READY {
  background: var(--wf-active-bg);
  border: 1px dashed var(--wf-active-border);
}

.section-tag.content-SYSTEM READY svg {
  color: var(--wf-active-dot);
}

.section-tag.completed {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
}

.section-tag.completed svg {
  color: #059669;
}

.tag-num {
  font-size: 11px;
  font-weight: 700;
  color: #6b7280;
}

.section-tag.completed .tag-num {
  color: #059669;
}

.tag-title {
  font-size: 13px;
  font-weight: 500;
  color: #374151;
}

.tool-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: #f9fafb;
  color: #374151;
  border: 1px solid var(--wf-border);
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.2s ease;
}

.tool-icon {
  flex-shrink: 0;
}

/* Tool Colors - Monochrome (Deep Insight) */
.tool-badge.tool-purple {
  background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
  border-color: #374151;
  color: #f9fafb;
}
.tool-badge.tool-purple .tool-icon {
  stroke: #d1d5db;
}

/* Tool Colors - Monochrome (Panorama Search) */
.tool-badge.tool-blue {
  background: linear-gradient(135deg, #4b5563 0%, #374151 100%);
  border-color: #6b7280;
  color: #f3f4f6;
}
.tool-badge.tool-blue .tool-icon {
  stroke: #e5e7eb;
}

/* Tool Colors - Monochrome (Agent Interview) */
.tool-badge.tool-green {
  background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
  border-color: #d1d5db;
  color: #111827;
}
.tool-badge.tool-green .tool-icon {
  stroke: #4b5563;
}

/* Tool Colors - Monochrome (Quick Search) */
.tool-badge.tool-gray {
  background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
  border-color: #e5e7eb;
  color: #111827;
}
.tool-badge.tool-gray .tool-icon {
  stroke: #4b5563;
}

/* Tool Colors - Monochrome (Graph Stats) */
.tool-badge.tool-cyan {
  background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
  border-color: #9ca3af;
  color: #111827;
}
.tool-badge.tool-cyan .tool-icon {
  stroke: #4b5563;
}

/* Tool Colors - Monochrome (Entity Query) */
.tool-badge.tool-pink {
  background: linear-gradient(135deg, #e5e7eb 0%, #d1d5db 100%);
  border-color: #6b7280;
  color: #111827;
}
.tool-badge.tool-pink .tool-icon {
  stroke: #4b5563;
}

/* Tool Colors - Gray (Default) */
.tool-badge.tool-gray {
  background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
  border-color: #d1d5db;
  color: #374151;
}
.tool-badge.tool-gray .tool-icon {
  stroke: #4b5563;
}

.tool-params {
  margin-top: 10px;
  background: transparent;
  border-radius: 0;
  padding: 10px 0 0 0;
  border-top: 1px dashed var(--wf-divider);
  overflow-x: auto;
}

.tool-params pre {
  margin: 0;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: #4b5563;
  white-space: pre-wrap;
  word-break: break-all;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 10px;
}

/* Unified Action Buttons */
.action-btn {
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}

.action-btn:hover {
  background: #e5e7eb;
  color: #374151;
  border-color: #d1d5db;
}

/* Result Wrapper */
.result-wrapper {
  background: transparent;
  border: none;
  border-top: 1px solid var(--wf-divider);
  border-radius: 0;
  padding: 12px 0 0 0;
}

.result-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.result-tool {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
}

.result-size {
  font-size: 10px;
  color: #6b7280;
  font-family: 'JetBrains Mono', monospace;
}

.result-raw {
  margin-top: 10px;
  max-height: 300px;
  overflow-y: auto;
}

.result-raw pre {
  margin: 0;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  white-space: pre-wrap;
  word-break: break-word;
  color: #374151;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  padding: 10px;
  border-radius: 6px;
}

.raw-preview {
  margin: 0;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  white-space: pre-wrap;
  word-break: break-word;
  color: #6b7280;
}

/* Legacy toggle-raw removed - using unified .action-btn */

/* LLM Response */
.llm-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.meta-tag {
  font-size: 11px;
  padding: 3px 8px;
  background: #f3f4f6;
  color: #6b7280;
  border-radius: 4px;
}

.meta-tag.active {
  background: #dbeafe;
  color: #1e40af;
}

.meta-tag.final-answer {
  background: #d1fae5;
  color: #059669;
  font-weight: 600;
}

.final-answer-hint {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
  padding: 10px 14px;
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  border-radius: 6px;
  color: #065f46;
  font-size: 12px;
  font-weight: 500;
}

.final-answer-hint svg {
  flex-shrink: 0;
}

.llm-content {
  margin-top: 10px;
  max-height: 200px;
  overflow-y: auto;
}

.llm-content pre {
  margin: 0;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  white-space: pre-wrap;
  word-break: break-word;
  color: #4b5563;
  background: #f3f4f6;
  padding: 10px;
  border-radius: 6px;
}

/* Complete Banner */
.complete-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  border-radius: 8px;
  color: #065f46;
  font-weight: 600;
  font-size: 14px;
}

.next-step-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: calc(100% - 40px);
  margin: 4px 20px 0 20px;
  padding: 14px 20px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  background: #1f2937;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.next-step-btn:hover {
  background: #374151;
}

.next-step-btn svg {
  transition: transform 0.2s ease;
}

.next-step-btn:hover svg {
  transform: translateX(4px);
}

/* Workflow Empty */
.workflow-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #9ca3af;
  font-size: 13px;
}

.empty-pulse {
  width: 24px;
  height: 24px;
  background: #e5e7eb;
  border-radius: 50%;
  margin-bottom: 16px;
  animation: pulse-ring 1.5s infinite;
}

@keyframes pulse-ring {
  0%,
  100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.2);
    opacity: 0.5;
  }
}

/* Timeline Transitions */
.timeline-item-enter-active {
  transition: all 0.4s ease;
}

.timeline-item-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

/* ========== Structured Result Display Components ========== */

/* Common Styles - using :deep() for dynamic components */
:deep(.stat-row) {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

:deep(.stat-box) {
  flex: 1;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 10px 8px;
  text-align: center;
}

:deep(.stat-box .stat-num) {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: #111827;
  font-family: 'JetBrains Mono', monospace;
}

:deep(.stat-box .stat-label) {
  display: block;
  font-size: 10px;
  color: #9ca3af;
  margin-top: 2px;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

:deep(.stat-box.highlight) {
  background: #ecfdf5;
  border-color: #a7f3d0;
}

:deep(.stat-box.highlight .stat-num) {
  color: #059669;
}

:deep(.stat-box.muted) {
  background: #f9fafb;
  border-color: #e5e7eb;
}

:deep(.stat-box.muted .stat-num) {
  color: #6b7280;
}

:deep(.query-display) {
  background: #f9fafb;
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 12px;
  color: #374151;
  margin-bottom: 12px;
  border: 1px solid #e5e7eb;
  line-height: 1.5;
}

:deep(.expand-details) {
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  padding: 8px 14px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.expand-details:hover) {
  border-color: #d1d5db;
  color: #374151;
}

:deep(.detail-content) {
  margin-top: 14px;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 14px;
}

:deep(.section-label) {
  font-size: 11px;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid #f3f4f6;
}

/* Facts Section */
:deep(.facts-section) {
  margin-bottom: 14px;
}

:deep(.fact-row) {
  display: flex;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.fact-row:last-child) {
  border-bottom: none;
}

:deep(.fact-row.active) {
  background: #ecfdf5;
  margin: 0 -10px;
  padding: 8px 10px;
  border-radius: 6px;
  border-bottom: none;
}

:deep(.fact-idx) {
  min-width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f4f6;
  border-radius: 6px;
  font-size: 10px;
  font-weight: 700;
  color: #6b7280;
  flex-shrink: 0;
}

:deep(.fact-row.active .fact-idx) {
  background: #a7f3d0;
  color: #065f46;
}

:deep(.fact-text) {
  font-size: 12px;
  color: #4b5563;
  line-height: 1.6;
}

/* Entities Section */
:deep(.entities-section) {
  margin-bottom: 14px;
}

:deep(.entity-chips) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

:deep(.entity-chip) {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 6px 12px;
}

:deep(.chip-name) {
  font-size: 12px;
  font-weight: 500;
  color: #111827;
}

:deep(.chip-type) {
  font-size: 10px;
  color: #9ca3af;
  background: #e5e7eb;
  padding: 1px 6px;
  border-radius: 3px;
}

/* Relations Section */
:deep(.relations-section) {
  margin-bottom: 14px;
}

:deep(.relation-row) {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  flex-wrap: wrap;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.relation-row:last-child) {
  border-bottom: none;
}

:deep(.rel-node) {
  font-size: 12px;
  font-weight: 500;
  color: #111827;
  background: #f3f4f6;
  padding: 4px 10px;
  border-radius: 4px;
}

:deep(.rel-edge) {
  font-size: 10px;
  font-weight: 600;
  color: var(--text-primary);
  background: #4f46e5;
  padding: 3px 10px;
  border-radius: 10px;
}

/* ========== Interview Display - Conversation Style ========== */
:deep(.interview-display) {
  padding: 0;
}

/* Header */
:deep(.interview-display .interview-header) {
  padding: 0;
  background: transparent;
  border-bottom: none;
  margin-bottom: 16px;
}

:deep(.interview-display .header-main) {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

:deep(.interview-display .header-title) {
  font-family: 'JetBrains Mono', monospace;
  font-size: 13px;
  font-weight: 600;
  color: #111827;
  letter-spacing: -0.01em;
}

:deep(.interview-display .header-stats) {
  display: flex;
  align-items: center;
  gap: 6px;
}

:deep(.interview-display .stat-item) {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

:deep(.interview-display .stat-value) {
  font-size: 14px;
  font-weight: 600;
  color: #4f46e5;
  font-family: 'JetBrains Mono', monospace;
}

:deep(.interview-display .stat-label) {
  font-size: 11px;
  color: #9ca3af;
  text-transform: lowercase;
}

:deep(.interview-display .stat-divider) {
  color: #d1d5db;
  font-size: 12px;
}

:deep(.interview-display .stat-size) {
  font-size: 11px;
  color: #9ca3af;
  font-family: 'JetBrains Mono', monospace;
}

:deep(.interview-display .header-topic) {
  margin-top: 4px;
  font-size: 12px;
  color: #6b7280;
  line-height: 1.5;
}

/* Agent Tabs - Card Style */
:deep(.interview-display .agent-tabs) {
  display: flex;
  gap: 8px;
  padding: 0 0 14px 0;
  background: transparent;
  border-bottom: 1px solid #f3f4f6;
  overflow-x: auto;
  overflow-y: hidden;
  scrollbar-width: thin;
  scrollbar-color: #e5e7eb transparent;
}

:deep(.interview-display .agent-tabs::-webkit-scrollbar) {
  height: 4px;
}

:deep(.interview-display .agent-tabs::-webkit-scrollbar-track) {
  background: transparent;
}

:deep(.interview-display .agent-tabs::-webkit-scrollbar-thumb) {
  background: #e5e7eb;
  border-radius: 2px;
}

:deep(.interview-display .agent-tabs::-webkit-scrollbar-thumb:hover) {
  background: #d1d5db;
}

:deep(.interview-display .agent-tab) {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}

:deep(.interview-display .agent-tab:hover) {
  background: #f3f4f6;
  border-color: #d1d5db;
  color: #374151;
}

:deep(.interview-display .agent-tab.active) {
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  border-color: #a5b4fc;
  color: #4338ca;
  box-shadow: 0 1px 2px rgba(99, 102, 241, 0.1);
}

:deep(.interview-display .tab-avatar) {
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  color: #6b7280;
  font-size: 10px;
  font-weight: 700;
  border-radius: 50%;
  flex-shrink: 0;
}

:deep(.interview-display .agent-tab:hover .tab-avatar) {
  background: #d1d5db;
}

:deep(.interview-display .agent-tab.active .tab-avatar) {
  background: #6366f1;
  color: var(--text-primary);
}

:deep(.interview-display .tab-name) {
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Interview Detail */
:deep(.interview-display .interview-detail) {
  padding: 12px 0;
  background: transparent;
}

/* Agent Profile - No card */
:deep(.interview-display .agent-profile) {
  display: flex;
  gap: 12px;
  padding: 0;
  background: transparent;
  border: none;
  margin-bottom: 16px;
}

:deep(.interview-display .profile-avatar) {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  color: #6b7280;
  font-size: 14px;
  font-weight: 600;
  border-radius: 50%;
  flex-shrink: 0;
}

:deep(.interview-display .profile-info) {
  flex: 1;
  min-width: 0;
}

:deep(.interview-display .profile-name) {
  font-size: 13px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 2px;
}

:deep(.interview-display .profile-role) {
  font-size: 11px;
  color: #6b7280;
  margin-bottom: 4px;
}

:deep(.interview-display .profile-bio) {
  font-size: 11px;
  color: #9ca3af;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Selection Reason - Reason for selection */
:deep(.interview-display .selection-reason) {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 12px 14px;
  margin-bottom: 16px;
}

:deep(.interview-display .reason-label) {
  font-size: 11px;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  margin-bottom: 6px;
}

:deep(.interview-display .reason-content) {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.6;
}

/* Q&A Thread - Clean list */
:deep(.interview-display .qa-thread) {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

:deep(.interview-display .qa-pair) {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 0;
  background: transparent;
  border: none;
  border-radius: 0;
}

:deep(.interview-display .qa-question),
:deep(.interview-display .qa-answer) {
  display: flex;
  gap: 12px;
}

:deep(.interview-display .qa-badge) {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  border-radius: 4px;
  flex-shrink: 0;
}

:deep(.interview-display .q-badge) {
  background: transparent;
  color: #9ca3af;
  border: 1px solid #e5e7eb;
}

:deep(.interview-display .a-badge) {
  background: #4f46e5;
  color: var(--text-primary);
  border: 1px solid #4f46e5;
}

:deep(.interview-display .qa-content) {
  flex: 1;
  min-width: 0;
}

:deep(.interview-display .qa-sender) {
  font-size: 11px;
  font-weight: 600;
  color: #9ca3af;
  margin-bottom: 4px;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

:deep(.interview-display .qa-text) {
  font-size: 13px;
  color: #374151;
  line-height: 1.6;
}

:deep(.interview-display .qa-answer) {
  background: transparent;
  padding: 0;
  border: none;
  margin-top: 0;
}

:deep(.interview-display .answer-default) {
  opacity: 0.6;
}

:deep(.interview-display .default-text) {
  font-style: italic;
  color: #9ca3af;
}

:deep(.interview-display .qa-answer-header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

/* Platform Switch */
:deep(.interview-display .platform-switch) {
  display: flex;
  gap: 2px;
  background: transparent;
  padding: 0;
  border-radius: 0;
}

:deep(.interview-display .platform-btn) {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 6px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
  color: #9ca3af;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.interview-display .platform-btn:hover) {
  color: #6b7280;
}

:deep(.interview-display .platform-btn.active) {
  background: transparent;
  color: #4f46e5;
  border-color: #e5e7eb;
  box-shadow: none;
}

:deep(.interview-display .platform-icon) {
  flex-shrink: 0;
}

:deep(.interview-display .answer-text) {
  font-size: 13px;
  color: #111827;
  line-height: 1.6;
}

:deep(.interview-display .answer-text strong) {
  color: #111827;
  font-weight: 600;
}

:deep(.interview-display .expand-answer-btn) {
  display: inline-block;
  margin-top: 8px;
  padding: 0;
  background: transparent;
  border: none;
  border-bottom: 1px dotted #d1d5db;
  border-radius: 0;
  font-size: 11px;
  font-weight: 500;
  color: #9ca3af;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.interview-display .expand-answer-btn:hover) {
  background: transparent;
  color: #6b7280;
  border-bottom-style: solid;
}

/* Quotes Section - Clean list */
:deep(.interview-display .quotes-section) {
  background: transparent;
  border: none;
  border-top: 1px solid #f3f4f6;
  border-radius: 0;
  padding: 16px 0 0 0;
  margin-top: 16px;
}

:deep(.interview-display .quotes-header) {
  font-size: 11px;
  font-weight: 600;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 12px;
}

:deep(.interview-display .quotes-list) {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

:deep(.interview-display .quote-item) {
  margin: 0;
  padding: 10px 12px;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 12px;
  font-style: italic;
  color: #4b5563;
  line-height: 1.5;
}

/* Summary Section */
:deep(.interview-display .summary-section) {
  margin-top: 20px;
  padding: 16px 0 0 0;
  background: transparent;
  border: none;
  border-top: 1px solid #f3f4f6;
  border-radius: 0;
}

:deep(.interview-display .summary-header) {
  font-size: 11px;
  font-weight: 600;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 8px;
}

:deep(.interview-display .summary-content) {
  font-size: 13px;
  color: #374151;
  line-height: 1.6;
}

/* Markdown styles in summary */
:deep(.interview-display .summary-content h2),
:deep(.interview-display .summary-content h3),
:deep(.interview-display .summary-content h4),
:deep(.interview-display .summary-content h5) {
  margin: 12px 0 8px 0;
  font-weight: 600;
  color: #111827;
}

:deep(.interview-display .summary-content h2) {
  font-size: 15px;
}

:deep(.interview-display .summary-content h3) {
  font-size: 14px;
}

:deep(.interview-display .summary-content h4),
:deep(.interview-display .summary-content h5) {
  font-size: 13px;
}

:deep(.interview-display .summary-content p) {
  margin: 8px 0;
}

:deep(.interview-display .summary-content strong) {
  font-weight: 600;
  color: #111827;
}

:deep(.interview-display .summary-content em) {
  font-style: italic;
}

:deep(.interview-display .summary-content ul),
:deep(.interview-display .summary-content ol) {
  margin: 8px 0;
  padding-left: 20px;
}

:deep(.interview-display .summary-content li) {
  margin: 4px 0;
}

:deep(.interview-display .summary-content blockquote) {
  margin: 8px 0;
  padding-left: 12px;
  border-left: 3px solid #e5e7eb;
  color: #6b7280;
  font-style: italic;
}

/* Markdown styles in quotes */
:deep(.interview-display .quote-item strong) {
  font-weight: 600;
  color: #374151;
}

:deep(.interview-display .quote-item em) {
  font-style: italic;
}

/* ========== Enhanced Insight Display Styles ========== */
:deep(.insight-display) {
  padding: 0;
}

:deep(.insight-header) {
  padding: 12px 16px;
  background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%);
  border-radius: 8px 8px 0 0;
  border: 1px solid #c4b5fd;
  border-bottom: none;
}

:deep(.insight-header .header-main) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

:deep(.insight-header .header-title) {
  font-size: 14px;
  font-weight: 700;
  color: #6d28d9;
}

:deep(.insight-header .header-stats) {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
}

:deep(.insight-header .stat-item) {
  display: flex;
  align-items: baseline;
  gap: 2px;
}

:deep(.insight-header .stat-value) {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  color: #7c3aed;
}

:deep(.insight-header .stat-label) {
  color: #8b5cf6;
  font-size: 10px;
}

:deep(.insight-header .stat-divider) {
  color: #c4b5fd;
  margin: 0 4px;
}

:deep(.insight-header .stat-size) {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: #9ca3af;
}

:deep(.insight-header .header-topic) {
  font-size: 13px;
  color: #5b21b6;
  line-height: 1.5;
}

:deep(.insight-header .header-scenario) {
  margin-top: 6px;
  font-size: 11px;
  color: #7c3aed;
}

:deep(.insight-header .scenario-label) {
  font-weight: 600;
}

:deep(.insight-tabs) {
  display: flex;
  gap: 2px;
  padding: 8px 12px;
  background-color: var(--bg-secondary);
  border: 1px solid #e5e7eb;
  border-top: none;
}

:deep(.insight-tab) {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.insight-tab:hover) {
  background: #f3f4f6;
  color: #374151;
}

:deep(.insight-tab.active) {
  background-color: var(--bg-primary);
  color: #7c3aed;
  border-color: #c4b5fd;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.insight-content) {
  padding: 12px;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-top: none;
  border-radius: 0 0 8px 8px;
}

:deep(.insight-display .panel-header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.insight-display .panel-title) {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
}

:deep(.insight-display .panel-count) {
  font-size: 10px;
  color: #9ca3af;
}

:deep(.insight-display .facts-list),
:deep(.insight-display .relations-list),
:deep(.insight-display .subqueries-list) {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

:deep(.insight-display .entities-grid) {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

:deep(.insight-display .fact-item) {
  display: flex;
  gap: 10px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.insight-display .fact-number) {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  border-radius: 50%;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  color: #6b7280;
}

:deep(.insight-display .fact-content) {
  flex: 1;
  font-size: 12px;
  color: #374151;
  line-height: 1.6;
}

/* Entity Tag Styles - Compact multi-column layout */
:deep(.insight-display .entity-tag) {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  cursor: default;
  transition: all 0.15s ease;
}

:deep(.insight-display .entity-tag:hover) {
  background: #f3f4f6;
  border-color: #d1d5db;
}

:deep(.insight-display .entity-tag .entity-name) {
  font-size: 12px;
  font-weight: 500;
  color: #111827;
}

:deep(.insight-display .entity-tag .entity-type) {
  font-size: 9px;
  color: #7c3aed;
  background: #ede9fe;
  padding: 1px 4px;
  border-radius: 3px;
}

:deep(.insight-display .entity-tag .entity-fact-count) {
  font-size: 9px;
  color: #9ca3af;
  margin-left: 2px;
}

/* Legacy entity card styles for backwards compatibility */
:deep(.insight-display .entity-card) {
  padding: 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

:deep(.insight-display .entity-header) {
  display: flex;
  align-items: center;
  gap: 10px;
}

:deep(.insight-display .entity-info) {
  flex: 1;
}

:deep(.insight-display .entity-card .entity-name) {
  font-size: 13px;
  font-weight: 600;
  color: #111827;
}

:deep(.insight-display .entity-card .entity-type) {
  font-size: 10px;
  color: #7c3aed;
  background: #ede9fe;
  padding: 2px 6px;
  border-radius: 4px;
  display: inline-block;
  margin-top: 2px;
}

:deep(.insight-display .entity-card .entity-fact-count) {
  font-size: 10px;
  color: #9ca3af;
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
}

:deep(.insight-display .entity-summary) {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #e5e7eb;
  font-size: 11px;
  color: #6b7280;
  line-height: 1.5;
}

/* Relation Item Styles */
:deep(.insight-display .relation-item) {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.insight-display .rel-source),
:deep(.insight-display .rel-target) {
  padding: 4px 8px;
  background-color: var(--bg-primary);
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  color: #374151;
}

:deep(.insight-display .rel-arrow) {
  display: flex;
  align-items: center;
  gap: 4px;
  flex: 1;
}

:deep(.insight-display .rel-line) {
  flex: 1;
  height: 1px;
  background: #d1d5db;
}

:deep(.insight-display .rel-label) {
  padding: 2px 6px;
  background: #ede9fe;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
  color: #7c3aed;
  white-space: nowrap;
}

/* Sub-query Styles */
:deep(.insight-display .subquery-item) {
  display: flex;
  gap: 10px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.insight-display .subquery-number) {
  flex-shrink: 0;
  padding: 2px 6px;
  background: #7c3aed;
  border-radius: 4px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  color: var(--text-primary);
}

:deep(.insight-display .subquery-text) {
  font-size: 12px;
  color: #374151;
  line-height: 1.5;
}

/* Expand Button */
:deep(.insight-display .expand-btn),
:deep(.panorama-display .expand-btn),
:deep(.quick-search-display .expand-btn) {
  display: block;
  width: 100%;
  margin-top: 12px;
  padding: 8px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
  text-align: center;
}

:deep(.insight-display .expand-btn:hover),
:deep(.panorama-display .expand-btn:hover),
:deep(.quick-search-display .expand-btn:hover) {
  background: #f3f4f6;
  color: #374151;
  border-color: #d1d5db;
}

/* Empty State */
:deep(.insight-display .empty-state),
:deep(.panorama-display .empty-state),
:deep(.quick-search-display .empty-state) {
  padding: 24px;
  text-align: center;
  font-size: 12px;
  color: #9ca3af;
}

/* ========== Enhanced Panorama Display Styles ========== */
:deep(.panorama-display) {
  padding: 0;
}

:deep(.panorama-header) {
  padding: 12px 16px;
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  border-radius: 8px 8px 0 0;
  border: 1px solid #93c5fd;
  border-bottom: none;
}

:deep(.panorama-header .header-main) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

:deep(.panorama-header .header-title) {
  font-size: 14px;
  font-weight: 700;
  color: #1d4ed8;
}

:deep(.panorama-header .header-stats) {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
}

:deep(.panorama-header .stat-item) {
  display: flex;
  align-items: baseline;
  gap: 2px;
}

:deep(.panorama-header .stat-value) {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  color: #2563eb;
}

:deep(.panorama-header .stat-label) {
  color: #60a5fa;
  font-size: 10px;
}

:deep(.panorama-header .stat-divider) {
  color: #93c5fd;
  margin: 0 4px;
}

:deep(.panorama-header .stat-size) {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: #9ca3af;
}

:deep(.panorama-header .header-topic) {
  font-size: 13px;
  color: #1e40af;
  line-height: 1.5;
}

:deep(.panorama-tabs) {
  display: flex;
  gap: 2px;
  padding: 8px 12px;
  background-color: var(--bg-secondary);
  border: 1px solid #e5e7eb;
  border-top: none;
}

:deep(.panorama-tab) {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.panorama-tab:hover) {
  background: #f3f4f6;
  color: #374151;
}

:deep(.panorama-tab.active) {
  background-color: var(--bg-primary);
  color: #2563eb;
  border-color: #93c5fd;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.panorama-content) {
  padding: 12px;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-top: none;
  border-radius: 0 0 8px 8px;
}

:deep(.panorama-display .panel-header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.panorama-display .panel-title) {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
}

:deep(.panorama-display .panel-count) {
  font-size: 10px;
  color: #9ca3af;
}

:deep(.panorama-display .facts-list) {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

:deep(.panorama-display .fact-item) {
  display: flex;
  gap: 10px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.panorama-display .fact-item.active) {
  background: #f9fafb;
  border-color: #e5e7eb;
}

:deep(.panorama-display .fact-item.historical) {
  background: #f9fafb;
  border-color: #e5e7eb;
}

:deep(.panorama-display .fact-number) {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  border-radius: 50%;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  color: #6b7280;
}

:deep(.panorama-display .fact-item.active .fact-number) {
  background: #e5e7eb;
  color: #6b7280;
}

:deep(.panorama-display .fact-item.historical .fact-number) {
  background: #9ca3af;
  color: var(--text-primary);
}

:deep(.panorama-display .fact-content) {
  flex: 1;
  font-size: 12px;
  color: #374151;
  line-height: 1.6;
}

:deep(.panorama-display .fact-time) {
  display: block;
  font-size: 10px;
  color: #9ca3af;
  margin-bottom: 4px;
  font-family: 'JetBrains Mono', monospace;
}

:deep(.panorama-display .fact-text) {
  display: block;
}

/* Entities Grid */
:deep(.panorama-display .entities-grid) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

:deep(.panorama-display .entity-tag) {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.panorama-display .entity-name) {
  font-size: 12px;
  font-weight: 500;
  color: #374151;
}

:deep(.panorama-display .entity-type) {
  font-size: 10px;
  color: #2563eb;
  background: #dbeafe;
  padding: 2px 6px;
  border-radius: 4px;
}

/* ========== Enhanced Quick Search Display Styles ========== */
:deep(.quick-search-display) {
  padding: 0;
}

:deep(.quicksearch-header) {
  padding: 12px 16px;
  background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
  border-radius: 8px 8px 0 0;
  border: 1px solid #fdba74;
  border-bottom: none;
}

:deep(.quicksearch-header .header-main) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

:deep(.quicksearch-header .header-title) {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

:deep(.quicksearch-header .header-stats) {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
}

:deep(.quicksearch-header .stat-item) {
  display: flex;
  align-items: baseline;
  gap: 2px;
}

:deep(.quicksearch-header .stat-value) {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  color: var(--text-secondary);
}

:deep(.quicksearch-header .stat-label) {
  color: #fb923c;
  font-size: 10px;
}

:deep(.quicksearch-header .stat-divider) {
  color: #fdba74;
  margin: 0 4px;
}

:deep(.quicksearch-header .stat-size) {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: #9ca3af;
}

:deep(.quicksearch-header .header-query) {
  font-size: 13px;
  color: #9a3412;
  line-height: 1.5;
}

:deep(.quicksearch-header .query-label) {
  font-weight: 600;
}

:deep(.quicksearch-tabs) {
  display: flex;
  gap: 2px;
  padding: 8px 12px;
  background-color: var(--bg-secondary);
  border: 1px solid #e5e7eb;
  border-top: none;
}

:deep(.quicksearch-tab) {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.15s ease;
}

:deep(.quicksearch-tab:hover) {
  background: #f3f4f6;
  color: #374151;
}

:deep(.quicksearch-tab.active) {
  background-color: var(--bg-primary);
  color: var(--text-secondary);
  border-color: #fdba74;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.quicksearch-content) {
  padding: 12px;
  background-color: var(--bg-primary);
  border: 1px solid #e5e7eb;
  border-top: none;
  border-radius: 0 0 8px 8px;
}

/* When there are no tabs, content connects directly to header */
:deep(.quicksearch-content.no-tabs) {
  border-top: none;
}

:deep(.quick-search-display .panel-header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.quick-search-display .panel-title) {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
}

:deep(.quick-search-display .panel-count) {
  font-size: 10px;
  color: #9ca3af;
}

:deep(.quick-search-display .facts-list) {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

:deep(.quick-search-display .fact-item) {
  display: flex;
  gap: 10px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.quick-search-display .fact-item.active) {
  background: #f9fafb;
  border-color: #e5e7eb;
}

:deep(.quick-search-display .fact-number) {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  border-radius: 50%;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  color: #6b7280;
}

:deep(.quick-search-display .fact-item.active .fact-number) {
  background: #e5e7eb;
  color: #6b7280;
}

:deep(.quick-search-display .fact-content) {
  flex: 1;
  font-size: 12px;
  color: #374151;
  line-height: 1.6;
}

/* Edges Panel */
:deep(.quick-search-display .edges-list) {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

:deep(.quick-search-display .edge-item) {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.quick-search-display .edge-source),
:deep(.quick-search-display .edge-target) {
  padding: 4px 8px;
  background-color: var(--bg-primary);
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  color: #374151;
}

:deep(.quick-search-display .edge-arrow) {
  display: flex;
  align-items: center;
  gap: 4px;
  flex: 1;
}

:deep(.quick-search-display .edge-line) {
  flex: 1;
  height: 1px;
  background: #d1d5db;
}

:deep(.quick-search-display .edge-label) {
  padding: 2px 6px;
  background-color: var(--bg-tertiary);
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
}

/* Nodes Grid */
:deep(.quick-search-display .nodes-grid) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

:deep(.quick-search-display .node-tag) {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
}

:deep(.quick-search-display .node-name) {
  font-size: 12px;
  font-weight: 500;
  color: #374151;
}

:deep(.quick-search-display .node-type) {
  font-size: 10px;
  color: var(--text-secondary);
  background-color: var(--bg-tertiary);
  padding: 2px 6px;
  border-radius: 4px;
}

/* Console Logs - and Step3Simulation.vue Be consistent */
.console-logs {
  background-color: var(--bg-secondary);
  color: var(--text-secondary);
  padding: 16px;
  font-family: 'JetBrains Mono', monospace;
  border-top: 1px solid var(--border-highlight);
  flex-shrink: 0;
}

.log-header {
  display: flex;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-highlight);
  padding-bottom: 8px;
  margin-bottom: 8px;
  font-size: 10px;
  color: var(--text-secondary);
}

.log-title {
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.log-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
  height: 100px;
  overflow-y: auto;
  padding-right: 4px;
}

.log-content::-webkit-scrollbar {
  width: 4px;
}
.log-content::-webkit-scrollbar-thumb {
  background-color: var(--bg-tertiary);
  border-radius: 2px;
}

.log-line {
  font-size: 11px;
  line-height: 1.5;
}

.log-msg {
  color: var(--text-muted);
  word-break: break-all;
}

.log-msg.error {
  color: var(--text-primary);
}
.log-msg.warning {
  color: var(--text-secondary);
}
.log-msg.success {
  color: var(--text-muted);
}
</style>
