import api from './index';

export function getLLMProviders() {
  return api.get('/api/v1/config/llm_providers');
}
