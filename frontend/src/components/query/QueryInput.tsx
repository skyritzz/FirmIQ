import { useState, KeyboardEvent } from 'react';
import { Send, Sparkles } from 'lucide-react';
import { useQueryStore } from '../../store/queryStore';

interface QueryInputProps {
  onSubmit: (query: string, language: string, filters?: Record<string, unknown>) => void;
  disabled?: boolean;
}

const languages = [
  { code: 'en', label: 'EN' },
  { code: 'hi', label: 'हिं' },
  { code: 'mr', label: 'मर' },
];

const docTypes = ['All', 'Contracts', 'Judgments', 'Briefs', 'Compliance'];

export default function QueryInput({ onSubmit, disabled }: QueryInputProps) {
  const { currentQuery, setCurrentQuery, language, setLanguage, docTypeFilter, setDocTypeFilter } =
    useQueryStore();
  const [isFocused, setIsFocused] = useState(false);

  const handleSubmit = () => {
    if (!currentQuery.trim() || disabled) return;
    const filters: Record<string, unknown> = {};
    if (docTypeFilter && docTypeFilter !== 'All') {
      filters.doc_type = docTypeFilter.toLowerCase().replace(/s$/, '');
    }
    onSubmit(currentQuery.trim(), language, Object.keys(filters).length ? filters : undefined);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto space-y-4">
      {/* Main Input */}
      <div
        className={`relative rounded border transition-all duration-300 ${
          isFocused
            ? 'border-firmiq-accent/50 shadow-[0_0_30px_rgba(201,168,76,0.15)]'
            : 'border-firmiq-border hover:border-firmiq-border/80'
        } bg-firmiq-surface`}
      >
        <div className="flex items-start p-1">
          <Sparkles className="w-5 h-5 text-firmiq-accent/60 mt-3.5 ml-3 flex-shrink-0" />
          <textarea
            value={currentQuery}
            onChange={(e) => setCurrentQuery(e.target.value)}
            onFocus={() => setIsFocused(true)}
            onBlur={() => setIsFocused(false)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything about your documents... e.g. What are the penalty clauses in the Sharma & Co agreement?"
            className="flex-1 bg-transparent border-none outline-none resize-none text-firmiq-text-primary placeholder-firmiq-muted text-sm p-3 min-h-[60px] max-h-[200px]"
            rows={2}
            disabled={disabled}
          />
          <button
            onClick={handleSubmit}
            disabled={disabled || !currentQuery.trim()}
            className={`mt-2 mr-2 p-2.5 rounded transition-all duration-200 ${
              disabled || !currentQuery.trim()
                ? 'bg-firmiq-muted/20 text-firmiq-muted cursor-not-allowed'
                : 'bg-firmiq-accent hover:bg-firmiq-accent-hover text-white active:scale-95 shadow-lg shadow-firmiq-accent/20'
            }`}
          >
            <Send className="w-4 h-4" />
          </button>
        </div>

        {/* Bottom bar with language and shortcuts */}
        <div className="flex items-center justify-between px-4 py-2 border-t border-firmiq-border/50">
          {/* Language selector */}
          <div className="flex items-center gap-1">
            {languages.map((lang) => (
              <button
                key={lang.code}
                onClick={() => setLanguage(lang.code as 'en' | 'hi' | 'mr')}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-all duration-200 ${
                  language === lang.code
                    ? 'bg-firmiq-accent/15 text-firmiq-accent border border-firmiq-accent/30'
                    : 'text-firmiq-muted hover:text-firmiq-text-secondary'
                }`}
              >
                {lang.label}
              </button>
            ))}
          </div>

          <span className="text-xs text-firmiq-muted">
            ⌘ + Enter to submit
          </span>
        </div>
      </div>

      {/* Document Type Filters */}
      <div className="flex items-center gap-2 justify-center">
        {docTypes.map((type) => (
          <button
            key={type}
            onClick={() => {
              const newFilter = type === 'All' ? null : type;
              if (docTypeFilter !== newFilter) {
                setDocTypeFilter(newFilter);
                if (currentQuery.trim() && !disabled) {
                  const filters: Record<string, unknown> = {};
                  if (newFilter && newFilter !== 'All') {
                    filters.doc_type = newFilter.toLowerCase().replace(/s$/, '');
                  }
                  onSubmit(currentQuery.trim(), language, Object.keys(filters).length ? filters : undefined);
                }
              }
            }}
            className={`px-3 py-1.5 rounded text-xs font-medium transition-all duration-200 ${
              (docTypeFilter === null && type === 'All') || docTypeFilter === type
                ? 'bg-firmiq-accent/15 text-firmiq-accent border border-firmiq-accent/30'
                : 'bg-firmiq-surface text-firmiq-muted hover:text-firmiq-text-secondary border border-firmiq-border'
            }`}
          >
            {type}
          </button>
        ))}
      </div>
    </div>
  );
}
