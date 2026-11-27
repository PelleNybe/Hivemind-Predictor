<template>
  <div class="kol-injector">
    <div
      class="kol-header"
      @click="isOpen = !isOpen"
      role="button"
      tabindex="0"
      :aria-expanded="isOpen"
      @keydown.enter.prevent="isOpen = !isOpen"
      @keydown.space.prevent="isOpen = !isOpen"
    >
      <div class="header-left">
        <span class="diamond-icon">◇</span>
        <span class="title">Inject Custom KOLs (Optional)</span>
        <span class="badge" v-if="kols.length > 0"
          >{{ kols.length }} Custom</span
        >
      </div>
      <span class="toggle-icon">{{ isOpen ? '−' : '+' }}</span>
    </div>
    <div class="kol-content" v-show="isOpen">
      <div class="kol-list" v-if="kols.length > 0">
        <div class="kol-item" v-for="(kol, index) in kols" :key="index">
          <div class="kol-info">
            <span class="kol-name">{{ kol.name }}</span>
            <span class="kol-role">{{ kol.occupation || 'Influencer' }}</span>
          </div>
          <button
            class="remove-btn"
            aria-label="Remove KOL"
            @click="removeKol(index)"
          >
            ×
          </button>
        </div>
      </div>
      <div class="add-kol-form">
        <input
          aria-label="KOL Name"
          v-model="newKol.name"
          placeholder="Enter Name..."
          class="kol-input"
        />
        <input
          aria-label="KOL Occupation"
          v-model="newKol.occupation"
          placeholder="Enter Occupation"
          class="kol-input"
        />
        <input
          aria-label="KOL Location"
          v-model="newKol.bio"
          placeholder="Enter Bio / Traits"
          class="kol-input"
        />
        <button class="add-btn" @click="addKol" :disabled="!newKol.name">
          Add KOL
        </button>
      </div>
    </div>
  </div>
</template>
<script setup>
import { ref, watch } from 'vue';
const props = defineProps({
  modelValue: {
    type: Array,
    default: () => [],
  },
});
const emit = defineEmits(['update:modelValue']);
const isOpen = ref(false);
const kols = ref([...props.modelValue]);
const newKol = ref({
  name: '',
  occupation: '',
  bio: '',
  traits: ['influential', 'vocal'],
  interested_topics: ['trending'],
});
const addKol = () => {
  if (newKol.value.name) {
    kols.value.push({ ...newKol.value });
    newKol.value = {
      name: '',
      occupation: '',
      bio: '',
      traits: ['influential', 'vocal'],
      interested_topics: ['trending'],
    };
    emit('update:modelValue', kols.value);
  }
};
const removeKol = (index) => {
  kols.value.splice(index, 1);
  emit('update:modelValue', kols.value);
};
watch(
  () => props.modelValue,
  (newVal) => {
    kols.value.splice(0, kols.value.length, ...newVal);
  },
  { deep: true }
);
</script>
<style scoped>
.kol-injector {
  border: 1px solid var(--border);
  background: var(--white);
  margin-top: 15px;
}
.kol-header {
  padding: 15px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  background-color: var(--bg-secondary);
  user-select: none;
}
.kol-header:hover {
  background-color: var(--bg-tertiary);
}
.kol-header:focus-visible {
  outline: 2px solid var(--black);
  outline-offset: -2px;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.title {
  font-weight: 520;
  font-size: 0.95rem;
}
.badge {
  background: var(--black);
  color: var(--white);
  padding: 2px 6px;
  font-size: 0.7rem;
  font-family: var(--font-mono);
  border-radius: 2px;
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease;
}
.badge:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0, 255, 170, 0.2);
}
.toggle-icon {
  font-size: 1.2rem;
  font-weight: bold;
}
.kol-content {
  padding: 15px;
  border-top: 1px solid var(--border);
}
.kol-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 15px;
}
.kol-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  border: 1px solid var(--border-color);
  background: #fdfdfd;
}
.kol-info {
  display: flex;
  gap: 15px;
  align-items: center;
}
.kol-name {
  font-weight: bold;
  font-family: var(--font-mono);
}
.kol-role {
  font-size: 0.8rem;
  color: var(--gray-text);
}
.remove-btn {
  background: none;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
  color: var(--text-muted);
}
.remove-btn:hover {
  color: red;
}
.add-kol-form {
  display: flex;
  gap: 10px;
}
.kol-input {
  flex: 1;
  padding: 8px;
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 0.85rem;
}
.add-btn {
  background: var(--black);
  color: var(--white);
  border: none;
  padding: 0 15px;
  cursor: pointer;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: bold;
}
.add-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
