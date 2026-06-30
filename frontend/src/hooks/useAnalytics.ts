import { useState, useEffect, useCallback } from 'react';
import api from '../lib/api';

export interface KPIs {
  total_documents: number;
  total_queries: number;
  avg_grounding_score: number;
  avg_latency_ms: number;
}

export interface DailyQueryCount {
  date: string;
  count: number;
}

export interface DocTypeDistribution {
  doc_type: string;
  count: number;
}

export interface GroundingOverTime {
  date: string;
  avg_score: number;
  count: number;
}

export interface LatencyBucket {
  range: string;
  count: number;
}

export interface TopDocument {
  document_id: number;
  filename: string;
  query_count: number;
}

export function useAnalytics() {
  const [kpis, setKpis] = useState<KPIs | null>(null);
  const [queriesPerDay, setQueriesPerDay] = useState<DailyQueryCount[]>([]);
  const [docDistribution, setDocDistribution] = useState<DocTypeDistribution[]>([]);
  const [groundingOverTime, setGroundingOverTime] = useState<GroundingOverTime[]>([]);
  const [latencyDistribution, setLatencyDistribution] = useState<LatencyBucket[]>([]);
  const [topDocuments, setTopDocuments] = useState<TopDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAll = useCallback(async () => {
    try {
      setLoading(true);
      const [kpiRes, dailyRes, docTypeRes, groundingRes, latencyRes, topDocsRes] =
        await Promise.allSettled([
          api.get('/analytics/kpis'),
          api.get('/analytics/queries-per-day'),
          api.get('/analytics/doc-type-distribution'),
          api.get('/analytics/grounding-over-time'),
          api.get('/analytics/latency-distribution'),
          api.get('/analytics/top-queried-documents'),
        ]);

      if (kpiRes.status === 'fulfilled') setKpis(kpiRes.value.data);
      if (dailyRes.status === 'fulfilled') setQueriesPerDay(dailyRes.value.data);
      if (docTypeRes.status === 'fulfilled') setDocDistribution(docTypeRes.value.data);
      if (groundingRes.status === 'fulfilled') setGroundingOverTime(groundingRes.value.data);
      if (latencyRes.status === 'fulfilled') setLatencyDistribution(latencyRes.value.data);
      if (topDocsRes.status === 'fulfilled') setTopDocuments(topDocsRes.value.data);

      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch analytics');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  return {
    kpis,
    queriesPerDay,
    docDistribution,
    groundingOverTime,
    latencyDistribution,
    topDocuments,
    loading,
    error,
    refresh: fetchAll,
  };
}
