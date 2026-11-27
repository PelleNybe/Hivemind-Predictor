<template>
  <div
    class="custom-cursor"
    :class="{ 'is-hovering': isHovering }"
    :style="{ transform: `translate3d(${posX}px, ${posY}px, 0)` }"
  >
    <div class="cursor-dot"></div>
    <div class="cursor-ring"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const posX = ref(-100);
const posY = ref(-100);
const isHovering = ref(false);

let requestRef = null;
let mouseX = -100;
let mouseY = -100;

const onMouseMove = (e) => {
  mouseX = e.clientX;
  mouseY = e.clientY;

  // Instantly check hover state to avoid lag
  const target = e.target;
  isHovering.value =
    window.getComputedStyle(target).cursor === 'pointer' ||
    target.tagName.toLowerCase() === 'a' ||
    target.tagName.toLowerCase() === 'button' ||
    target.closest('a') ||
    target.closest('button');
};

const updateCursor = () => {
  posX.value += (mouseX - posX.value) * 0.2;
  posY.value += (mouseY - posY.value) * 0.2;
  requestRef = requestAnimationFrame(updateCursor);
};

onMounted(() => {
  // Check user preference for reduced motion
  const prefersReducedMotion = window.matchMedia(
    '(prefers-reduced-motion: reduce)'
  ).matches;
  if (!prefersReducedMotion) {
    window.addEventListener('mousemove', onMouseMove);
    requestRef = requestAnimationFrame(updateCursor);
    document.body.classList.add('hide-default-cursor');
  }
});

onUnmounted(() => {
  window.removeEventListener('mousemove', onMouseMove);
  if (requestRef) cancelAnimationFrame(requestRef);
  document.body.classList.remove('hide-default-cursor');
});
</script>

<style>
body.hide-default-cursor,
body.hide-default-cursor * {
  cursor: none !important;
}
</style>

<style scoped>
.custom-cursor {
  position: fixed;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 9999;
  mix-blend-mode: difference;
}

.cursor-dot {
  position: absolute;
  top: -4px;
  left: -4px;
  width: 8px;
  height: 8px;
  background-color: white;
  border-radius: 50%;
  transition: transform 0.2s ease-out;
}

.cursor-ring {
  position: absolute;
  top: -16px;
  left: -16px;
  width: 32px;
  height: 32px;
  border: 1px solid white;
  border-radius: 50%;
  transition:
    transform 0.2s ease-out,
    width 0.2s ease-out,
    height 0.2s ease-out,
    top 0.2s ease-out,
    left 0.2s ease-out;
}

.is-hovering .cursor-dot {
  transform: scale(0);
}

.is-hovering .cursor-ring {
  top: -24px;
  left: -24px;
  width: 48px;
  height: 48px;
  background-color: rgba(255, 255, 255, 0.1);
}
</style>
