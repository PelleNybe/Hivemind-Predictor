import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

// First, mock the dependencies BEFORE importing the module to be tested
vi.mock('socket.io-client', () => {
  return {
    io: vi.fn(() => ({
      on: vi.fn(),
    })),
  };
});

// Use import() to ensure mock applies before module execution,
// though with vitest hoisted mocks, standard import should work too.
import socket, { onDebouncedSimulationUpdate } from '../api/socket.js';

describe('socket.js', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.runOnlyPendingTimers();
    vi.useRealTimers();
  });

  describe('onDebouncedSimulationUpdate', () => {
    it('should debounce socket events and call the callback with the latest data', () => {
      const callback = vi.fn();

      onDebouncedSimulationUpdate(callback, 500);

      // Extract the event listener passed to socket.on
      expect(socket.on).toHaveBeenCalledWith(
        'simulation_update',
        expect.any(Function)
      );
      const eventHandler = socket.on.mock.calls[0][1];

      // Simulate multiple events arriving before the debounce delay
      eventHandler({ id: 1, state: 'starting' });
      eventHandler({ id: 2, state: 'running' });

      // Fast-forward time, but not enough to trigger the callback
      vi.advanceTimersByTime(250);
      expect(callback).not.toHaveBeenCalled();

      // Another event arrives, timer resets
      eventHandler({ id: 3, state: 'finished' });

      // Fast-forward past the original delay - shouldn't trigger because of reset
      vi.advanceTimersByTime(300);
      expect(callback).not.toHaveBeenCalled();

      // Fast-forward past the new delay
      vi.advanceTimersByTime(250);

      // Callback should be called exactly once with the *last* event's data
      expect(callback).toHaveBeenCalledTimes(1);
      expect(callback).toHaveBeenCalledWith({ id: 3, state: 'finished' });
    });

    it('should use default delay of 500ms if not specified', () => {
      const callback = vi.fn();

      onDebouncedSimulationUpdate(callback);

      const eventHandler = socket.on.mock.calls[0][1];
      eventHandler({ id: 1 });

      vi.advanceTimersByTime(499);
      expect(callback).not.toHaveBeenCalled();

      vi.advanceTimersByTime(1);
      expect(callback).toHaveBeenCalledTimes(1);
    });

    it('should handle multiple subscribers independently without timer interference', () => {
      const callback1 = vi.fn();
      const callback2 = vi.fn();

      // Clear any previous mock calls to be safe
      socket.on.mockClear();

      // Register two independent subscribers
      onDebouncedSimulationUpdate(callback1, 500);
      onDebouncedSimulationUpdate(callback2, 500);

      const eventHandler1 = socket.on.mock.calls[0][1];
      const eventHandler2 = socket.on.mock.calls[1][1];

      // Both receive an event at the same time
      eventHandler1({ id: 1 });
      eventHandler2({ id: 1 });

      // Fast-forward 250ms
      vi.advanceTimersByTime(250);

      // First handler gets another event, resetting its timer
      eventHandler1({ id: 2 });

      // Fast-forward another 250ms (total 500ms for handler 2)
      vi.advanceTimersByTime(250);

      // Callback 2 should fire (500ms elapsed since its last event)
      expect(callback2).toHaveBeenCalledTimes(1);
      expect(callback2).toHaveBeenCalledWith({ id: 1 });

      // Callback 1 should NOT fire yet (only 250ms elapsed since its last event)
      expect(callback1).not.toHaveBeenCalled();

      // Fast-forward another 250ms (total 500ms for handler 1)
      vi.advanceTimersByTime(250);

      // Now callback 1 should fire
      expect(callback1).toHaveBeenCalledTimes(1);
      expect(callback1).toHaveBeenCalledWith({ id: 2 });
    });
  });
});
