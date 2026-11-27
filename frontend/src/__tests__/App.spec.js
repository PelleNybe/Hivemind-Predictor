import { describe, it, expect } from 'vitest';
import { mount } from '@vue/test-utils';
import App from '../App.vue';

// A test router to satisfy router-view
const testAppRouter = {
  template: '<div><slot></slot></div>',
};

// Create a test router instance
import { createRouter, createWebHistory } from 'vue-router';

const router = createRouter({
  history: createWebHistory(),
  routes: [{ path: '/', component: { template: '<div>Home</div>' } }],
});

describe('App.vue', () => {
  it('renders correctly', () => {
    const wrapper = mount(App, {
      global: {
        plugins: [router],
        stubs: {
          RouterView: testAppRouter,
        },
      },
    });
    expect(wrapper.exists()).toBe(true);
  });
});
