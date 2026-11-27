import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount } from '@vue/test-utils';
import SystemMonitor from '../components/SystemMonitor.vue';
import socket from '@/api/socket';

vi.mock('@/api/socket', () => ({
  default: {
    on: vi.fn(),
    off: vi.fn(),
  }
}));

describe('SystemMonitor.vue', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders correctly initially', () => {
    const wrapper = mount(SystemMonitor);
    expect(wrapper.exists()).toBe(true);
    expect(wrapper.find('.system-monitor-overlay').classes()).toContain('visible');
  });

  it('registers socket event listener on mount', () => {
    mount(SystemMonitor);
    expect(socket.on).toHaveBeenCalledWith('system_metrics', expect.any(Function));
  });

  it('unregisters socket event listener on unmount', () => {
    const wrapper = mount(SystemMonitor);
    wrapper.unmount();
    expect(socket.off).toHaveBeenCalledWith('system_metrics');
  });

  it('updates metrics when socket emits data', async () => {
    const wrapper = mount(SystemMonitor);

    const onCallback = socket.on.mock.calls[0][1];

    // Simulate metric update
    onCallback({
      cpu_percent: 45.6,
      memory_percent: 60.1,
      network_recv_kbps: 1024,
      network_sent_kbps: 2048,
    });

    await wrapper.vm.$nextTick();

    // Values should be rounded and formatted correctly
    expect(wrapper.html()).toContain('46%'); // CPU
    expect(wrapper.html()).toContain('60%'); // Memory
    expect(wrapper.html()).toContain('3.0 MB/s'); // Net
  });
});
