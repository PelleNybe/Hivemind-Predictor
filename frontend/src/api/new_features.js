import service from './index';

export const getSimulationReplay = (simulationId) => {
  return service.get(`/api/simulation/${simulationId}/replay`);
};

export const getRelationshipNetwork = (simulationId) => {
  return service.get(`/api/simulation/${simulationId}/network`);
};

export const getTopicTrends = (simulationId) => {
  return service.get(`/api/simulation/${simulationId}/trends`);
};

export const getInfluenceLeaderboard = (simulationId) => {
  return service.get(`/api/simulation/${simulationId}/leaderboard`);
};

export const getAnomalies = (simulationId) => {
  return service.get(`/api/simulation/${simulationId}/anomalies`);
};
