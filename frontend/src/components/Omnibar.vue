<template>
  <!-- eslint-disable vue/no-v-html -->
  <Transition name="fade">
    <div
      v-if="isVisible"
      class="omnibar-overlay"
      @click="close"
      role="button"
      tabindex="0"
      @keydown.enter.prevent="close"
      @keydown.space.prevent="close"
      aria-label="Interactive Element"
    >
      <div class="omnibar-container" @click.stop>
        <div class="omnibar-header">
          <svg
            class="search-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <input
            aria-label="Command Input"
            ref="searchInput"
            v-model="query"
            type="text"
            class="omnibar-input"
            placeholder="Search Command..."
            @keydown.down.prevent="navigate(1)"
            @keydown.up.prevent="navigate(-1)"
            @keydown.enter.prevent="executeSelected"
            @keydown.esc.prevent="close"
          />
          <div class="esc-hint">ESC</div>
        </div>
        <div class="omnibar-results" ref="resultsContainer">
          <div v-if="filteredCommands.length === 0" class="no-results">
            No results found for "{{ query }}"
          </div>
          <div
            v-for="(group, groupName) in groupedCommands"
            :key="groupName"
            class="result-group"
          >
            <div class="group-title" v-if="group.length > 0">
              {{ groupName }}
            </div>
            <div
              v-for="cmd in group"
              :key="cmd.id"
              class="result-item"
              :class="{ 'is-selected': cmd.id === selectedId }"
              @mouseover="selectedId = cmd.id"
              @click="executeCommand(cmd)"
              role="button"
              tabindex="0"
              @keydown.enter.prevent="executeCommand(cmd)"
              @keydown.space.prevent="executeCommand(cmd)"
              aria-label="Interactive Element"
            >
              <!-- eslint-disable-next-line vue/no-v-html -->
              <div class="cmd-icon" v-html="DOMPurify.sanitize(cmd.icon)"></div>
              <div class="cmd-details">
                <span class="cmd-title">{{ cmd.title }}</span>
                <span v-if="cmd.subtitle" class="cmd-subtitle">{{
                  cmd.subtitle
                }}</span>
              </div>
              <div class="cmd-shortcut" v-if="cmd.shortcut">
                {{ cmd.shortcut }}
              </div>
            </div>
          </div>
        </div>
        <div class="omnibar-footer">
          <span class="footer-hint">↑↓ to navigate</span>
          <span class="footer-hint">↵ to select</span>
        </div>
      </div>
    </div>
  </Transition>
</template>
<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue';
import DOMPurify from 'dompurify';
import { useRouter } from 'vue-router';
const router = useRouter();
const isVisible = ref(false);
const query = ref('');
const searchInput = ref(null);
const selectedId = ref(null);
const emit = defineEmits(['close']);
// Icons
const ICONS = {
  nav: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"></polyline></svg>',
  agent:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>',
  system:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>',
  action:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>',
};
// Base Commands
const commands = ref([
  {
    id: 'nav-home',
    title: 'Go to Home',
    group: 'Navigation',
    icon: ICONS.nav,
    action: () => router.push('/'),
  },
  {
    id: 'nav-new',
    title: 'Start New Prediction',
    group: 'Navigation',
    icon: ICONS.nav,
    action: () => router.push('/process'),
  },
  {
    id: 'nav-history',
    title: 'View History',
    group: 'Navigation',
    icon: ICONS.nav,
    action: () => {
      router.push('/');
      setTimeout(() => window.scrollTo(0, 1000), 500);
    },
  },
  {
    id: 'sys-theme',
    title: 'Toggle Monochrome Contrast',
    group: 'System',
    icon: ICONS.system,
    action: () => document.body.classList.toggle('high-contrast'),
  },
  {
    id: 'act-pause',
    title: 'Pause Simulation',
    group: 'Actions',
    icon: ICONS.action,
    shortcut: 'Cmd+P',
    action: () => console.log('Pause'),
  },
  {
    id: 'act-inject',
    title: 'Inject Variable',
    subtitle: 'Add a sudden event to the timeline',
    group: 'Actions',
    icon: ICONS.action,
    shortcut: 'Cmd+I',
    action: () => console.log('Inject'),
  },
]);
const commandsMap = computed(() => {
  return new Map(commands.value.map((cmd) => [cmd.id, cmd]));
});
const filteredCommands = computed(() => {
  if (!query.value) return commands.value;
  const q = query.value.toLowerCase();
  return commands.value.filter(
    (cmd) =>
      cmd.title.toLowerCase().includes(q) ||
      (cmd.subtitle && cmd.subtitle.toLowerCase().includes(q))
  );
});
const filteredMetadata = computed(() => {
  const ids = new Set();
  const groups = {};
  const indices = new Map();
  filteredCommands.value.forEach((cmd, index) => {
    ids.add(cmd.id);
    indices.set(cmd.id, index);
    if (!groups[cmd.group]) groups[cmd.group] = [];
    groups[cmd.group].push(cmd);
  });
  return { ids, groups, indices };
});
const filteredCommandIds = computed(() => filteredMetadata.value.ids);
const groupedCommands = computed(() => filteredMetadata.value.groups);
const filteredCommandIndices = computed(() => filteredMetadata.value.indices);
// Update selection when list changes
watch(filteredCommands, (newFiltered) => {
  if (newFiltered.length > 0) {
    if (!filteredCommandIds.value.has(selectedId.value)) {
      selectedId.value = newFiltered[0].id;
    }
  } else {
    selectedId.value = null;
  }
});
const open = () => {
  isVisible.value = true;
  query.value = '';
  if (filteredCommands.value.length > 0) {
    selectedId.value = filteredCommands.value[0].id;
  }
  nextTick(() => {
    if (searchInput.value) searchInput.value.focus();
  });
};
const close = () => {
  isVisible.value = false;
  emit('close');
};
const navigate = (direction) => {
  if (filteredCommands.value.length === 0) return;
  const currentIndex = filteredCommandIndices.value.get(selectedId.value) ?? -1;
  let nextIndex = currentIndex + direction;
  if (nextIndex < 0) nextIndex = filteredCommands.value.length - 1;
  if (nextIndex >= filteredCommands.value.length) nextIndex = 0;
  selectedId.value = filteredCommands.value[nextIndex].id;
  // Basic scroll into view logic
  nextTick(() => {
    const selectedEl = document.querySelector('.result-item.is-selected');
    if (selectedEl) {
      selectedEl.scrollIntoView({ block: 'nearest' });
    }
  });
};
const executeSelected = () => {
  if (!selectedId.value) return;
  const cmd = commandsMap.value.get(selectedId.value);
  if (cmd) executeCommand(cmd);
};
const executeCommand = (cmd) => {
  if (cmd.action) cmd.action();
  close();
};
const handleGlobalKeydown = (e) => {
  // Cmd+K or Ctrl+K
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault();
    if (isVisible.value) close();
    else open();
  }
  // Pause simulation shortcut hook
  if ((e.metaKey || e.ctrlKey) && e.key === 'p' && !isVisible.value) {
    // emit global event or handle here
  }
};
onMounted(() => {
  window.addEventListener('keydown', handleGlobalKeydown);
});
onUnmounted(() => {
  window.removeEventListener('keydown', handleGlobalKeydown);
});
defineExpose({ open, close });
</script>
<style scoped>
/* Feature 3: Global Command & Control Omnibar */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
.omnibar-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(8px);
  z-index: 9999;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 12vh;
}
.omnibar-container {
  width: 100%;
  max-width: 600px;
  background-color: #0a0a0a;
  border: 1px solid var(--border-highlight);
  border-radius: 12px;
  box-shadow:
    0 24px 60px rgba(0, 0, 0, 0.8),
    0 0 0 1px rgba(255, 255, 255, 0.05);
  overflow: hidden;
  font-family: 'Space Grotesk', system-ui, sans-serif;
  color: var(--text-primary);
}
.omnibar-header {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-highlight);
  position: relative;
}
.search-icon {
  width: 20px;
  height: 20px;
  color: var(--text-muted);
  margin-right: 12px;
}
.omnibar-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text-primary);
  font-size: 18px;
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 500;
}
.omnibar-input::placeholder {
  color: var(--text-secondary);
}
.esc-hint {
  font-size: 10px;
  font-weight: 700;
  color: var(--text-secondary);
  background: #1a1a1a;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--border-highlight);
  letter-spacing: 1px;
}
.omnibar-results {
  max-height: 400px;
  overflow-y: auto;
  padding: 8px 0;
}
/* Scrollbar */
.omnibar-results::-webkit-scrollbar {
  width: 6px;
}
.omnibar-results::-webkit-scrollbar-track {
  background: transparent;
}
.omnibar-results::-webkit-scrollbar-thumb {
  background-color: var(--bg-tertiary);
  border-radius: 3px;
}
.omnibar-results::-webkit-scrollbar-thumb:hover {
  background: #555;
}
.no-results {
  padding: 32px;
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
}
.result-group {
  margin-bottom: 8px;
}
.group-title {
  padding: 8px 20px;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.result-item {
  display: flex;
  align-items: center;
  padding: 12px 20px;
  cursor: pointer;
  transition: all 0.1s ease;
  border-left: 3px solid transparent;
}
.result-item.is-selected {
  background-color: #1a1a1a;
  border-left-color: var(--text-primary);
}
.cmd-icon {
  width: 16px;
  height: 16px;
  color: var(--text-muted);
  margin-right: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.result-item.is-selected .cmd-icon {
  color: var(--text-primary);
}
.cmd-details {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.cmd-title {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
}
.result-item.is-selected .cmd-title {
  color: var(--text-primary);
}
.cmd-subtitle {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}
.cmd-shortcut {
  font-size: 11px;
  font-family: 'JetBrains Mono', monospace;
  color: var(--text-secondary);
  background-color: var(--bg-tertiary);
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--border-highlight);
}
.omnibar-footer {
  display: flex;
  gap: 16px;
  padding: 12px 20px;
  background: #050505;
  border-top: 1px solid #1a1a1a;
}
.footer-hint {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 500;
}
</style>
