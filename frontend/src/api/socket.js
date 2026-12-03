import { io } from 'socket.io-client';
import { API_BASE_URL } from './index.js';

export { API_BASE_URL };

const socketUrl = API_BASE_URL ? API_BASE_URL.replace('/api/v1', '') : undefined;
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
