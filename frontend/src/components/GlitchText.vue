<template>
  <component
    :is="tag"
    class="glitch"
    :data-text="text"
    @mouseover="isHovered = true"
    @mouseleave="isHovered = false"
  >
    {{ text }}
  </component>
</template>

<script setup>
import { ref } from 'vue';

defineProps({
  text: {
    type: String,
    required: true,
  },
  tag: {
    type: String,
    default: 'h1',
  },
});

const isHovered = ref(false);
</script>

<style scoped>
.glitch {
  position: relative;
  display: inline-block;
  cursor: crosshair;
  transition: text-shadow 0.3s ease;
}

.glitch:hover {
  text-shadow:
    2px 2px 0px rgba(0, 0, 0, 0.1),
    -2px -2px 0px rgba(100, 100, 100, 0.2);
}

.glitch::before,
.glitch::after {
  content: attr(data-text);
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: transparent;
  pointer-events: none;
}

.glitch::before {
  left: 2px;
  text-shadow: -1px 0 rgba(0, 0, 0, 0.4);
  animation: glitch-anim-1 2.5s infinite linear alternate-reverse;
  clip-path: polygon(0 0, 100% 0, 100% 45%, 0 45%);
}

.glitch::after {
  left: -2px;
  text-shadow: 1px 0 rgba(0, 0, 0, 0.3);
  animation: glitch-anim-2 3.5s infinite linear alternate-reverse;
  clip-path: polygon(0 80%, 100% 20%, 100% 100%, 0 100%);
}

.glitch:hover::before {
  animation: glitch-anim-1 0.4s infinite linear alternate-reverse;
  left: 4px;
}

.glitch:hover::after {
  animation: glitch-anim-2 0.4s infinite linear alternate-reverse;
  left: -4px;
}

@keyframes glitch-anim-1 {
  0% {
    clip-path: polygon(0 20%, 100% 20%, 100% 21%, 0 21%);
  }
  20% {
    clip-path: polygon(0 33%, 100% 33%, 100% 33%, 0 33%);
  }
  40% {
    clip-path: polygon(0 44%, 100% 44%, 100% 44%, 0 44%);
  }
  60% {
    clip-path: polygon(0 50%, 100% 50%, 100% 20%, 0 20%);
  }
  80% {
    clip-path: polygon(0 70%, 100% 70%, 100% 70%, 0 70%);
  }
  100% {
    clip-path: polygon(0 80%, 100% 80%, 100% 80%, 0 80%);
  }
}

@keyframes glitch-anim-2 {
  0% {
    clip-path: polygon(0 25%, 100% 25%, 100% 30%, 0 30%);
  }
  15% {
    clip-path: polygon(0 3%, 100% 3%, 100% 3%, 0 3%);
  }
  50% {
    clip-path: polygon(0 5%, 100% 5%, 100% 20%, 0 20%);
  }
  65% {
    clip-path: polygon(0 20%, 100% 20%, 100% 20%, 0 20%);
  }
  80% {
    clip-path: polygon(0 10%, 100% 10%, 100% 10%, 0 10%);
  }
  100% {
    clip-path: polygon(0 30%, 100% 30%, 100% 30%, 0 30%);
  }
}

/* Reduced Motion */
@media (prefers-reduced-motion: reduce) {
  .glitch::before,
  .glitch::after {
    animation: none;
    text-shadow: none;
  }
}
</style>
