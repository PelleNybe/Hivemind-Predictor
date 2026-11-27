import { io } from 'socket.io-client';

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';

const socketUrl = API_BASE_URL.replace('/api/v1', '');
const socket = io(socketUrl, {
  autoConnect: false,
});

export default socket;

export const onDebouncedSimulationUpdate = (callback, delay = 500) => {
  let debounceTimer = null;
  socket.on('simulation_update', (data) => {
    if (debounceTimer) {
      clearTimeout(debounceTimer);
    }
    debounceTimer = setTimeout(() => {
      callback(data);
    }, delay);
  });
};
