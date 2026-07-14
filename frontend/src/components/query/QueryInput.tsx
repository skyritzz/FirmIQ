import React from 'react';
import { Send, Sparkles } from 'lucide-react';
import { useQueryStore } from '../../store/queryStore';

interface Props {
  onSubmit: (query: string, language: string, filters?: Record<string, unknown>) => void;
  disabled?: boolean;
}

export default function QueryInput({ onSubmit, disabled }: Props) {
  const { currentQuery, setCurrentQuery, language, docTypeFilter, setDocTypeFilter } = useQueryStore();

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!currentQuery.trim() || disabled) return;

    const filters: Record<string, unknown> = {};
    if (docTypeFilter && docTypeFilter !== 'All') {
      filters.doc_type = docTypeFilter.toLowerCase().replace(/s$/, '');
    }
    onSubmit(currentQuery.trim(), language, Object.keys(filters).length ? filters : undefined);
  };

  const filters = ['All', 'Contracts', 'Judgments', 'Briefs', 'Compliance'];

  return (
    <div className="w-full">
      <form onSubmit={handleSubmit} className="relative">
        <div className="bg-white border border-firmiq-border focus-within:border-firmiq-accent focus-within:shadow-[0_4px_20px_rgba(127,29,29,0.08)] transition-all duration-300 flex items-start p-2 rounded-2xl shadow-sm">
          <div className="p-3">
            <Sparkles className="w-5 h-5 text-firmiq-accent/70" />
          </div>
          <textarea
            value={currentQuery}
            onChange={(e) => setCurrentQuery(e.target.value)}
            disabled={disabled}
            placeholder="Ask anything about your documents... e.g. What are the penalty clauses?"
            className="flex-1 bg-transparent border-none focus:ring-0 resize-none h-16 py-3.5 px-2 text-[15px] text-firmiq-text-primary placeholder-firmiq-muted disabled:opacity-50 outline-none font-serif"
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit();
              }
            }}
          />
          <button
            type="submit"
            disabled={!currentQuery.trim() || disabled}
            className="self-end p-3 mb-1.5 mr-1.5 bg-firmiq-surface hover:bg-firmiq-border text-firmiq-text-secondary disabled:opacity-50 transition-colors rounded-xl"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
        
        {/* Hotkey hint */}
        <div className="absolute right-4 bottom-[-28px] text-[10px] text-firmiq-muted flex items-center gap-1.5 font-mono font-medium tracking-wide">
          <span className="px-1 border border-firmiq-border rounded shadow-sm bg-white">⌘</span>
          <span>+ Enter to submit</span>
        </div>
      </form>

      {/* Red Thread Stitched Divider */}
      <div className="mt-8 mb-6 border-b border-dashed border-firmiq-accent/40 w-1/2 mx-auto"></div>

      {/* Filters */}
      <div className="mt-8 flex justify-center gap-2">
        {filters.map((f) => {
          const isActive = (docTypeFilter === null && f === 'All') || docTypeFilter === f;
          return (
            <button
              key={f}
              type="button"
              onClick={() => {
                const newFilter = f === 'All' ? null : f;
                setDocTypeFilter(newFilter);
                if (currentQuery.trim() && !disabled) {
                  const submitFilters: Record<string, unknown> = {};
                  if (newFilter && newFilter !== 'All') {
                    submitFilters.doc_type = newFilter.toLowerCase().replace(/s$/, '');
                  }
                  onSubmit(currentQuery.trim(), language, Object.keys(submitFilters).length ? submitFilters : undefined);
                }
              }}
              className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-all duration-200 border ${
                isActive
                  ? 'bg-firmiq-accent text-white border-firmiq-accent shadow-sm'
                  : 'bg-white text-firmiq-text-secondary border-firmiq-border hover:border-firmiq-accent/40 hover:text-firmiq-text-primary shadow-sm'
              }`}
            >
              {f}
            </button>
          );
        })}
      </div>
    </div>
  );
}
