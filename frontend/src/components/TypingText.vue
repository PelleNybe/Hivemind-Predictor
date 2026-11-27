<template>
  <span class="typing-text">
    <slot name="prefix"></slot>
    <span class="text-content">{{ displayedText }}</span>
    <span v-if="cursor" class="cursor" :class="{ blinking: !isTyping }">_</span>
  </span>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue';

const props = defineProps({
  text: {
    type: String,
    required: true,
  },
  speed: {
    type: Number,
    default: 30, // ms per char
  },
  cursor: {
    type: Boolean,
    default: true,
  },
  delay: {
    type: Number,
    default: 0,
  },
  instant: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['complete']);

const displayedText = ref('');
const isTyping = ref(false);
let timeoutId = null;
let delayTimeoutId = null;

const startTyping = () => {
  clearTimeouts();
  displayedText.value = '';

  if (props.instant || props.speed === 0) {
    displayedText.value = props.text;
    emit('complete');
    return;
  }

  if (props.delay > 0) {
    delayTimeoutId = setTimeout(() => {
      typeCharacter(0);
    }, props.delay);
  } else {
    typeCharacter(0);
  }
};

const typeCharacter = (index) => {
  if (!props.text || index >= props.text.length) {
    isTyping.value = false;
    emit('complete');
    return;
  }

  isTyping.value = true;
  displayedText.value += props.text.charAt(index);

  // Add some randomness to typing speed for a more human feel
  const currentSpeed = props.speed + (Math.random() * props.speed * 0.5 - props.speed * 0.25);

  timeoutId = setTimeout(() => {
    typeCharacter(index + 1);
  }, currentSpeed);
};

const clearTimeouts = () => {
  if (timeoutId) clearTimeout(timeoutId);
  if (delayTimeoutId) clearTimeout(delayTimeoutId);
};

watch(() => props.text, (newText, oldText) => {
  if (newText !== oldText) {
    startTyping();
  }
});

onMounted(() => {
  startTyping();
});

onUnmounted(() => {
  clearTimeouts();
});
</script>

<style scoped>
.typing-text {
  display: inline-block;
}

.cursor {
  display: inline-block;
  width: 8px;
  margin-left: 2px;
  background-color: transparent;
  color: var(--text-primary, #fff);
  font-weight: bold;
}

.blinking {
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .blinking {
    animation: none;
    opacity: 1;
  }
}
</style>
