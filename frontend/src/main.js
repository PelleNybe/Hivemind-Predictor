import './assets/theme.css';
import { createApp } from 'vue';
import App from './App.vue';
import router from './router';

const app = createApp(App);

app.use(router);

// Global error handler to prevent app crashes
app.config.errorHandler = (err, vm, info) => {
  console.error('Global Vue Error:', err, info);
};

app.mount('#app');
