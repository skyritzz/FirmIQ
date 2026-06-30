import { Scale, Sparkles } from 'lucide-react';
import QueryInput from '../components/query/QueryInput';
import AnswerPanel from '../components/query/AnswerPanel';
import { useQuery } from '../hooks/useQuery';
import { useQueryStore } from '../store/queryStore';

export default function QueryPage() {
  const { executeQuery, isStreaming, currentStage, streamedAnswer, currentResult, error } =
    useQuery();
  const { currentQuery } = useQueryStore();

  const showWelcome = !isStreaming && !streamedAnswer && !currentResult && !error;

  return (
    <div className="max-w-4xl mx-auto">
      {/* Welcome Hero */}
      {showWelcome && (
        <div className="text-center mb-10 pt-8 animate-fade-in">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-firmiq-accent to-[#DFBE5C] rounded mb-4 shadow-xl shadow-firmiq-accent/20">
            <Scale className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold gradient-text mb-2">
            Legal Intelligence, Redefined
          </h1>
          <p className="text-firmiq-text-secondary max-w-lg mx-auto">
            Query your firm's documents in natural language. Get cited, grounded answers
            with full source attribution.
          </p>

          {/* Quick prompts */}
          <div className="mt-8 flex flex-wrap gap-2 justify-center max-w-2xl mx-auto">
            {[
              'What are the termination clauses in the Sharma Associates agreement?',
              'Summarize the SEBI compliance audit findings',
              'Compare penalty clauses across all contracts',
              'What are the key deadlines in the Delhi HC judgment?',
            ].map((prompt) => (
              <button
                key={prompt}
                onClick={() => useQueryStore.getState().setCurrentQuery(prompt)}
                className="glass-card-hover px-3 py-2 text-xs text-firmiq-text-secondary hover:text-firmiq-text-primary flex items-center gap-1.5"
              >
                <Sparkles className="w-3 h-3 text-firmiq-accent" />
                {prompt}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Query Input */}
      <QueryInput onSubmit={executeQuery} disabled={isStreaming} />

      {/* Answer Panel */}
      <AnswerPanel
        isStreaming={isStreaming}
        currentStage={currentStage}
        streamedAnswer={streamedAnswer}
        result={currentResult}
        error={error}
      />
    </div>
  );
}
