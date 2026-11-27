import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  generateReport,
  getReportStatus,
  getAgentLog,
  getConsoleLog,
  getReport,
  chatWithReport,
} from '../api/report';
import service from '../api/index';

vi.mock('../api/index', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
  requestWithRetry: vi.fn((fn) => fn()),
}));

describe('report API', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('generateReport', () => {
    it('calls service.post with correct arguments', async () => {
      const data = { simulation_id: '123' };
      service.post.mockResolvedValue({ success: true });

      await generateReport(data);

      expect(service.post).toHaveBeenCalledWith('/api/report/generate', data);
    });
  });

  describe('getReportStatus', () => {
    it('calls service.get with correct arguments', async () => {
      const reportId = '456';
      service.get.mockResolvedValue({ success: true });

      await getReportStatus(reportId);

      expect(service.get).toHaveBeenCalledWith('/api/report/generate/status', {
        params: { report_id: reportId },
      });
    });
  });

  describe('getAgentLog', () => {
    it('calls service.get with correct arguments and default fromLine', async () => {
      const reportId = '789';
      service.get.mockResolvedValue({ success: true });

      await getAgentLog(reportId);

      expect(service.get).toHaveBeenCalledWith(
        `/api/report/${reportId}/agent-log`,
        {
          params: { from_line: 0 },
        }
      );
    });

    it('calls service.get with correct arguments and specific fromLine', async () => {
      const reportId = '789';
      const fromLine = 10;
      service.get.mockResolvedValue({ success: true });

      await getAgentLog(reportId, fromLine);

      expect(service.get).toHaveBeenCalledWith(
        `/api/report/${reportId}/agent-log`,
        {
          params: { from_line: fromLine },
        }
      );
    });
  });

  describe('getConsoleLog', () => {
    it('calls service.get with correct arguments and default fromLine', async () => {
      const reportId = '101';
      service.get.mockResolvedValue({ success: true });

      await getConsoleLog(reportId);

      expect(service.get).toHaveBeenCalledWith(
        `/api/report/${reportId}/console-log`,
        {
          params: { from_line: 0 },
        }
      );
    });

    it('calls service.get with correct arguments and specific fromLine', async () => {
      const reportId = '101';
      const fromLine = 20;
      service.get.mockResolvedValue({ success: true });

      await getConsoleLog(reportId, fromLine);

      expect(service.get).toHaveBeenCalledWith(
        `/api/report/${reportId}/console-log`,
        {
          params: { from_line: fromLine },
        }
      );
    });
  });

  describe('getReport', () => {
    it('calls service.get with correct arguments', async () => {
      const reportId = '202';
      service.get.mockResolvedValue({ success: true });

      await getReport(reportId);

      expect(service.get).toHaveBeenCalledWith(`/api/report/${reportId}`);
    });

    it('returns the response data on success', async () => {
      const reportId = 'test-id';
      const mockResponse = { id: reportId, status: 'completed' };
      service.get.mockResolvedValue(mockResponse);

      const result = await getReport(reportId);

      expect(result).toEqual(mockResponse);
    });

    it('propagates the error when the API call fails', async () => {
      const reportId = 'failed-id';
      const mockError = new Error('Network Error');
      service.get.mockRejectedValue(mockError);

      await expect(getReport(reportId)).rejects.toThrow('Network Error');
    });
  });

  describe('chatWithReport', () => {
    it('calls service.post with correct arguments', async () => {
      const data = { simulation_id: '123', message: 'hello' };
      service.post.mockResolvedValue({ success: true });

      await chatWithReport(data);

      expect(service.post).toHaveBeenCalledWith('/api/report/chat', data);
    });
  });
});
