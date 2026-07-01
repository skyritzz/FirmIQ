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
    <div className="max-w-4xl mx-auto h-full flex flex-col pt-8 pb-12">
      {/* Welcome Hero */}
      {showWelcome && (
        <div className="text-center mb-12 pt-8 animate-fade-in">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-white rounded-2xl border border-firmiq-border mb-6 shadow-sm">
            <Scale className="w-6 h-6 text-firmiq-accent" />
          </div>
          <h1 className="text-[32px] font-bold text-firmiq-text-primary tracking-tight mb-4 font-serif">
            Legal Intelligence, Redefined.
          </h1>
          <p className="text-firmiq-text-secondary max-w-lg mx-auto text-[15px] leading-relaxed">
            Receive highly accurate, cited answers powered by your proprietary knowledge base.
          </p>

          {/* Quick prompts */}
          <div className="mt-12 grid grid-cols-2 gap-4 max-w-3xl mx-auto text-left">
            {[
              'What are the termination clauses in the Sharma Associates agreement?',
              'Summarize the SEBI compliance audit findings',
              'Compare penalty clauses across all contracts',
              'What are the key deadlines in the Delhi HC judgment?',
            ].map((prompt) => (
              <button
                key={prompt}
                onClick={() => useQueryStore.getState().setCurrentQuery(prompt)}
                className="bg-white border border-firmiq-border p-5 rounded-2xl text-[14px] text-firmiq-text-secondary hover:text-firmiq-text-primary hover:border-firmiq-accent/40 hover:shadow-md transition-all duration-300 text-left flex items-start gap-3 group"
              >
                <Sparkles className="w-4 h-4 text-firmiq-accent/50 group-hover:text-firmiq-accent mt-0.5 flex-shrink-0 transition-colors" />
                <span className="leading-relaxed font-medium">{prompt}</span>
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
