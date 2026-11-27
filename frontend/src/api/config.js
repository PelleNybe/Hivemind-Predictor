import api from './index';

export function getLLMProviders() {
  return api.get('/config/llm_providers');
}
