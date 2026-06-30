import { create } from 'zustand';

export interface Source {
  document_id: number | null;
  filename: string;
  page: number | null;
  section: string;
  chunk_text: string;
  score: number;
}

export interface QueryResult {
  query: string;
  answer: string;
  sources: Source[];
  groundingScore: number;
  chunksUsed: number;
  latencyMs: number;
  queryType: string;
  isSufficient: boolean;
  timestamp: Date;
}

export interface QueryHistoryItem {
  query: string;
  timestamp: Date;
  groundingScore: number;
}

interface QueryState {
  // Current query state
  currentQuery: string;
  language: 'en' | 'hi' | 'mr';
  docTypeFilter: string | null;
  isStreaming: boolean;
  currentStage: string;
  streamedAnswer: string;
  currentResult: QueryResult | null;
  error: string | null;

  // History
  queryHistory: QueryHistoryItem[];

  // Actions
  setCurrentQuery: (query: string) => void;
  setLanguage: (lang: 'en' | 'hi' | 'mr') => void;
  setDocTypeFilter: (filter: string | null) => void;
  setIsStreaming: (streaming: boolean) => void;
  setCurrentStage: (stage: string) => void;
  appendStreamedText: (text: string) => void;
  setCurrentResult: (result: QueryResult | null) => void;
  setError: (error: string | null) => void;
  addToHistory: (item: QueryHistoryItem) => void;
  resetQuery: () => void;
}

export const useQueryStore = create<QueryState>((set) => ({
  currentQuery: '',
  language: 'en',
  docTypeFilter: null,
  isStreaming: false,
  currentStage: '',
  streamedAnswer: '',
  currentResult: null,
  error: null,
  queryHistory: [],

  setCurrentQuery: (query) => set({ currentQuery: query }),
  setLanguage: (language) => set({ language }),
  setDocTypeFilter: (docTypeFilter) => set({ docTypeFilter }),
  setIsStreaming: (isStreaming) => set({ isStreaming }),
  setCurrentStage: (currentStage) => set({ currentStage }),
  appendStreamedText: (text) =>
    set((state) => ({ streamedAnswer: state.streamedAnswer + text })),
  setCurrentResult: (currentResult) => set({ currentResult }),
  setError: (error) => set({ error }),
  addToHistory: (item) =>
    set((state) => ({
      queryHistory: [item, ...state.queryHistory].slice(0, 10),
    })),
  resetQuery: () =>
    set({
      isStreaming: false,
      currentStage: '',
      streamedAnswer: '',
      currentResult: null,
      error: null,
    }),
}));
