import { useCallback } from 'react';
import { useQueryStore, type Source, type QueryResult } from '../store/queryStore';

/**
 * Hook for SSE streaming query execution.
 */
export function useQuery() {
  const store = useQueryStore();

  const executeQuery = useCallback(
    async (query: string, language: string, filters?: Record<string, unknown>) => {
      store.resetQuery();
      store.setIsStreaming(true);
      store.setCurrentStage('initializing');
      store.setCurrentQuery(query);

      try {
        const response = await fetch('/api/query', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query, language, filters }),
        });

        if (!response.ok) {
          throw new Error(`Query failed: ${response.statusText}`);
        }

        const reader = response.body?.getReader();
        if (!reader) throw new Error('No response body');

        const decoder = new TextDecoder();
        let buffer = '';
        let sources: Source[] = [];
        let metadata: Record<string, unknown> = {};

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          let currentEvent = 'message';
          for (const line of lines) {
            if (line.startsWith('event: ')) {
              currentEvent = line.slice(7).trim();
            } else if (line.startsWith('data: ')) {
              const dataStr = line.slice(6);
              try {
                const data = JSON.parse(dataStr);
                switch (currentEvent) {
                  case 'status':
                    store.setCurrentStage(data.stage || '');
                    break;
                  case 'token':
                    if (data.text !== undefined) {
                      store.appendStreamedText(data.text);
                    }
                    break;
                  case 'citations':
                    sources = data.sources || [];
                    break;
                  case 'metadata':
                    metadata = data;
                    break;
                  case 'error':
                    store.setError(data.message || 'Unknown error');
                    break;
                }
              } catch {
                // Skip unparseable data
              }
            } else if (line === '') {
              currentEvent = 'message'; // reset event on empty line
            }
          }
        }

        // Build final result
        const result: QueryResult = {
          query,
          answer: useQueryStore.getState().streamedAnswer,
          sources,
          groundingScore: (metadata.grounding_score as number) || 0,
          chunksUsed: (metadata.chunks_used as number) || 0,
          latencyMs: (metadata.latency_ms as number) || 0,
          queryType: (metadata.query_type as string) || 'factual',
          isSufficient: (metadata.is_sufficient as boolean) ?? true,
          timestamp: new Date(),
        };

        store.setCurrentResult(result);
        store.addToHistory({
          query,
          timestamp: new Date(),
          groundingScore: result.groundingScore,
        });
      } catch (err) {
        store.setError(err instanceof Error ? err.message : 'Query failed');
      } finally {
        store.setIsStreaming(false);
        store.setCurrentStage('');
      }
    },
    [store]
  );

  return {
    executeQuery,
    isStreaming: store.isStreaming,
    currentStage: store.currentStage,
    streamedAnswer: store.streamedAnswer,
    currentResult: store.currentResult,
    error: store.error,
    queryHistory: store.queryHistory,
  };
}
