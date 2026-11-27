import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  createSimulation,
  prepareSimulation,
  getPrepareStatus,
  getSimulation,
} from '../api/simulation';
import service from '../api/index';

vi.mock('../api/index', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
  requestWithRetry: vi.fn((fn) => fn()),
}));

describe('simulation API', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('createSimulation', () => {
    it('calls service.post with correct arguments', async () => {
      const data = { project_id: '123' };
      service.post.mockResolvedValue({ success: true });

      await createSimulation(data);

      expect(service.post).toHaveBeenCalledWith('/api/simulation/create', data);
    });
  });

  describe('prepareSimulation', () => {
    it('calls service.post with correct arguments', async () => {
      const data = { simulation_id: '456' };
      service.post.mockResolvedValue({ success: true });

      await prepareSimulation(data);

      expect(service.post).toHaveBeenCalledWith(
        '/api/simulation/prepare',
        data
      );
    });
  });

  describe('getPrepareStatus', () => {
    it('calls service.post with correct arguments', async () => {
      const data = { task_id: '789' };
      service.post.mockResolvedValue({ success: true });

      await getPrepareStatus(data);

      expect(service.post).toHaveBeenCalledWith(
        '/api/simulation/prepare/status',
        data
      );
    });
  });

  describe('getSimulation', () => {
    it('calls service.get with correct arguments', async () => {
      const simulationId = '123-abc';
      service.get.mockResolvedValue({ success: true });

      await getSimulation(simulationId);

      expect(service.get).toHaveBeenCalledWith(
        `/api/simulation/${simulationId}`
      );
    });

    it('returns the response data on success', async () => {
      const simulationId = 'test-id';
      const mockResponse = { id: simulationId, status: 'running' };
      service.get.mockResolvedValue(mockResponse);

      const result = await getSimulation(simulationId);

      expect(result).toEqual(mockResponse);
    });

    it('propagates the error when the API call fails', async () => {
      const simulationId = 'failed-id';
      const mockError = new Error('Network Error');
      service.get.mockRejectedValue(mockError);

      await expect(getSimulation(simulationId)).rejects.toThrow(
        'Network Error'
      );
    });
  });
});
