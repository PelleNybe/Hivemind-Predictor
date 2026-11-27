<template>
  <div class="scenario-templates">
    <div class="templates-header">
      <span class="diamond-icon">◇</span> Scenario Templates
    </div>
    <div class="templates-grid">
      <div
        v-for="(template, index) in templates"
        :key="index"
        class="template-card"
        @click="selectTemplate(template)"
        role="button"
        tabindex="0"
        :aria-label="'Select template: ' + template.name"
        @keydown.enter.prevent="selectTemplate(template)"
        @keydown.space.prevent="selectTemplate(template)"
      >
        <div class="template-icon">{{ template.icon }}</div>
        <div class="template-content">
          <div class="template-title">{{ template.name }}</div>
          <div class="template-desc">{{ template.description }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const emit = defineEmits(['select-template']);

const templates = ref([
  {
    name: 'Tech Product Launch',
    icon: '🚀',
    description: 'Simulate market reaction to a new smartphone announcement.',
    prompt:
      'If Apple announces a foldable iPhone tomorrow, what kind of public opinion and market reaction will it trigger?',
    fileName: 'apple_foldable_leak.txt',
    fileContent:
      'Recent leaks suggest Apple is preparing to announce a foldable iPhone with a self-healing display and Apple Pencil support next week at a starting price of $1999.',
  },
  {
    name: 'PR Crisis',
    icon: '🚨',
    description: 'Simulate public backlash and brand damage during a crisis.',
    prompt:
      'If a major fast-food chain is caught using expired meat in a viral video, how will the public react and what will be the impact on their stock?',
    fileName: 'fast_food_scandal.txt',
    fileContent:
      'A viral TikTok video allegedly showing employees at a major fast-food chain serving meat 5 days past its expiration date has garnered 10 million views in 12 hours. The hashtag #BoycottFastFood is trending.',
  },
  {
    name: 'Policy Change',
    icon: '🏛️',
    description: 'Predict the social impact of a controversial new policy.',
    prompt:
      'If the government mandates a 4-day work week with no pay cut for all companies over 50 employees, how will businesses and employees react?',
    fileName: '4day_workweek_bill.pdf',
    fileContent:
      'Draft legislation proposing a mandatory 4-day (32 hour) work week for all corporations with more than 50 employees. The bill explicitly forbids reducing base salaries to compensate for the reduced hours.',
  },
]);

const selectTemplate = (template) => {
  emit('select-template', template);
};
</script>

<style scoped>
.scenario-templates {
  margin-top: 20px;
  border: 1px solid var(--border);
  padding: 20px;
  background: var(--white);
}

.templates-header {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.templates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.template-card {
  border: 1px solid var(--border);
  padding: 15px;
  cursor: pointer;
  display: flex;
  gap: 15px;
  transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  background-color: var(--bg-secondary);
  border-radius: 8px;
  position: relative;
  overflow: hidden;
}

.template-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    135deg,
    rgba(244, 63, 94, 0.1),
    rgba(251, 146, 60, 0.1)
  );
  opacity: 0;
  transition: opacity 0.3s ease;
  z-index: 0;
}

.template-card:hover::before,
.template-card:focus-visible::before {
  opacity: 1;
}

.template-card:hover,
.template-card:focus-visible {
  outline: none;
  border-color: #f43f5e;
  background: var(--white);
  transform: translateY(-4px) scale(1.02);
  box-shadow:
    0 10px 20px rgba(0, 0, 0, 0.05),
    0 6px 6px rgba(0, 0, 0, 0.05);
  z-index: 1;
}

.template-icon,
.template-content {
  position: relative;
  z-index: 1;
}

.template-icon {
  font-size: 1.5rem;
}

.template-title {
  font-family: var(--font-mono);
  font-size: 0.9rem;
  font-weight: 700;
  margin-bottom: 5px;
  color: var(--black);
}

.template-desc {
  font-size: 0.75rem;
  color: var(--gray-text);
  line-height: 1.4;
}
</style>
