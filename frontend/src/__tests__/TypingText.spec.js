import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { mount } from '@vue/test-utils';
import TypingText from '../components/TypingText.vue';

describe('TypingText.vue', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders correctly initially', () => {
    const wrapper = mount(TypingText, {
      props: {
        text: 'Hello World',
        speed: 10
      }
    });
    expect(wrapper.exists()).toBe(true);
    expect(wrapper.find('.cursor').exists()).toBe(true);
  });

  it('types out text over time', async () => {
    const wrapper = mount(TypingText, {
      props: {
        text: 'Test',
        speed: 10,
        delay: 0
      }
    });

    // Initially empty
    expect(wrapper.find('.text-content').text()).toBe('');

    // Advance timers completely
    vi.runAllTimers();
    await wrapper.vm.$nextTick();

    // Should have typed full text
    expect(wrapper.find('.text-content').text()).toBe('Test');

    // Should emit complete
    expect(wrapper.emitted()).toHaveProperty('complete');
  });

  it('handles instant rendering', async () => {
    const wrapper = mount(TypingText, {
      props: {
        text: 'Instant',
        instant: true
      }
    });

    await wrapper.vm.$nextTick(); // Wait for onMounted / initial text update

    expect(wrapper.find('.text-content').text()).toBe('Instant');
    expect(wrapper.emitted()).toHaveProperty('complete');
  });

  it('handles delay correctly', async () => {
    const wrapper = mount(TypingText, {
      props: {
        text: 'Delay',
        speed: 10,
        delay: 100
      }
    });

    expect(wrapper.find('.text-content').text()).toBe('');

    vi.advanceTimersByTime(50);
    await wrapper.vm.$nextTick();

    expect(wrapper.find('.text-content').text()).toBe('');

    vi.advanceTimersByTime(60);
    await wrapper.vm.$nextTick();

    expect(wrapper.find('.text-content').text()).not.toBe('');
  });

  it('restarts typing when text prop changes', async () => {
    const wrapper = mount(TypingText, {
      props: {
        text: 'First',
        speed: 10
      }
    });

    vi.runAllTimers();
    await wrapper.vm.$nextTick();

    expect(wrapper.find('.text-content').text()).toBe('First');

    await wrapper.setProps({ text: 'Second' });
    // Don't assert empty state here because setting props is asynchronous
    // and component might have immediately typed the first character 'S'
    // after `setProps` triggered the watcher and `$nextTick`.

    vi.runAllTimers();
    await wrapper.vm.$nextTick();

    expect(wrapper.find('.text-content').text()).toBe('Second');
  });

  it('cleans up on unmount', () => {
    const clearTimeoutSpy = vi.spyOn(window, 'clearTimeout');

    const wrapper = mount(TypingText, {
      props: {
        text: 'Cleanup',
        delay: 100
      }
    });

    wrapper.unmount();

    expect(clearTimeoutSpy).toHaveBeenCalled();
  });
});
