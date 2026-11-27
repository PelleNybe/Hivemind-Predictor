<template>
  <router-view v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
  <div class="crt-overlay"></div>
  <Omnibar ref="omnibar" />
  <SystemMonitor />
</template>

<script setup>
import Cursor from './components/Cursor.vue'; // eslint-disable-line no-unused-vars
// use Vue Router to manage the page
import Omnibar from './components/Omnibar.vue';
import SystemMonitor from './components/SystemMonitor.vue';
</script>

<style>
:root {
  --font-sans:
    'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
    Helvetica, Arial, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
}
#app {
  font-family: var(--font-sans);
}
code,
pre {
  font-family: var(--font-mono);
}

/* Global style reset */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family:
    'Space Grotesk',
    -apple-system,
    BlinkMacSystemFont,
    'Segoe UI',
    Roboto,
    Helvetica,
    Arial,
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: var(--text-primary);
  background-color: #f8fafc;
}

/* Scroll bar style */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background-color: var(--bg-secondary);
}

::-webkit-scrollbar-thumb:hover {
  background-color: var(--bg-tertiary);
}

/* Global button styles */
button {
  font-family: inherit;
}
</style>

<style>
:root {
  --font-sans:
    'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
    Helvetica, Arial, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
}
#app {
  font-family: var(--font-sans);
}
code,
pre {
  font-family: var(--font-mono);
}

/* a11y focus outline */
*:focus-visible {
  outline: 2px solid #ec4899;
  outline-offset: 2px;
}
</style>

<style>
/* Global glitch animations and cool monochrome effects */
::selection {
  background-color: #f43f5e;
  color: var(--text-primary);
}

body {
  cursor: crosshair;
  background: linear-gradient(135deg, #e0c3fc 0%, #8ec5fc 100%);
  overflow-x: hidden;
}

/* Custom interactive scrollbar */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.5);
  border-left: 1px solid rgba(255, 255, 255, 0.3);
}

::-webkit-scrollbar-thumb {
  background: #a78bfa;
  transition: background 0.2s;
}

::-webkit-scrollbar-thumb:hover {
  background: #8b5cf6;
}

/* Button & Link Holographic/Glitch Effect */
button,
a {
  position: relative;
  transition:
    transform 0.2s cubic-bezier(0.25, 0.46, 0.45, 0.94),
    filter 0.2s;
}

button:hover,
a:hover {
  filter: contrast(1.2);
}

button:active,
a:active {
  transform: scale(0.98);
}

/* Page transitions */
.fade-enter-active,
.fade-leave-active {
  transition:
    opacity 0.4s ease,
    transform 0.4s cubic-bezier(0.25, 1, 0.5, 1);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>

<style>
/* Respect reduced motion preference for accessibility */
@media (prefers-reduced-motion: reduce) {
  *,
  ::before,
  ::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
</style>
