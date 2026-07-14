import { useState } from 'react';
import { AlertTriangle, GitBranch } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { QueryResult } from '../../store/queryStore';
import ConfidenceBar from './ConfidenceBar';
import SourceCard from './SourceCard';
import StreamingText from '../shared/StreamingText';
import CitationGraph from './CitationGraph';
import { highlightCitations } from '../../lib/utils';

interface AnswerPanelProps {
  isStreaming: boolean;
  currentStage: string;
  streamedAnswer: string;
  result: QueryResult | null;
  error: string | null;
}

const stageLabels: Record<string, string> = {
  initializing: 'Initializing query engine...',
  classifying: 'Classifying query...',
  expanding: 'Expanding search terms...',
  retrieving: 'Searching documents...',
  synthesizing: 'Generating answer...',
  citing: 'Extracting citations...',
};

export default function AnswerPanel({
  isStreaming,
  currentStage,
  streamedAnswer,
  result,
  error,
}: AnswerPanelProps) {

  if (error) {
    return (
      <div className="glass-card p-6 mt-6 animate-slide-up">
        <div className="flex items-center gap-3 text-firmiq-danger">
          <AlertTriangle className="w-5 h-5" />
          <div>
            <p className="font-medium">Query Failed</p>
            <p className="text-sm text-firmiq-text-secondary mt-1">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  if (!isStreaming && !streamedAnswer && !result) return null;

  return (
    <div className="mt-6 space-y-4 animate-slide-up">
      {/* Status Strip */}
      {isStreaming && currentStage && (
        <div className="flex items-center gap-3 px-4 py-3 rounded bg-firmiq-accent/5 border border-firmiq-accent/10">
          <div className="flex gap-1">
            {['initializing', 'retrieving', 'synthesizing', 'citing'].map((stage, i) => {
              const stageOrder = ['initializing', 'classifying', 'expanding', 'retrieving', 'synthesizing', 'citing'];
              const currentIndex = stageOrder.indexOf(currentStage);
              const stageIndex = stageOrder.indexOf(stage);
              const isActive = stageIndex === currentIndex;
              const isDone = stageIndex < currentIndex;

              return (
                <div
                  key={stage}
                  className={`h-1.5 w-12 rounded-full transition-all duration-500 ${
                    isDone
                      ? 'bg-firmiq-accent'
                      : isActive
                      ? 'bg-firmiq-accent animate-pulse'
                      : 'bg-firmiq-border'
                  }`}
                />
              );
            })}
          </div>
          <span className="text-sm text-firmiq-accent">
            {stageLabels[currentStage] || currentStage}
          </span>
        </div>
      )}

      {/* Answer */}
      {(streamedAnswer || result?.answer) && (
        <div className="glass-card p-6">
          {/* Animated Gold Rule */}
          <div className="h-[1px] w-full bg-gradient-to-r from-firmiq-accent to-transparent mb-4 gold-rule" />

          {/* Grounding Score */}
          {result && (
            <div className="mb-4">
              <ConfidenceBar score={result.groundingScore} />
            </div>
          )}

          {/* Low confidence warning with Red-Thread Signature */}
          {result && result.groundingScore < 0.4 && (
            <div className="mb-6 flex items-center gap-3 px-4 py-3 rounded-lg bg-[#F5F2EA]/50 border border-[#EBE8E0]">
              {/* Red Thread Marker */}
              <div className="w-1 h-8 rounded-full bg-firmiq-accent/80 shadow-[0_0_8px_rgba(138,51,36,0.3)]"></div>
              <AlertTriangle className="w-4 h-4 text-firmiq-accent flex-shrink-0" />
              <p className="text-[13px] text-firmiq-accent font-medium tracking-wide">
                Insufficient Evidence — the system could not find enough supporting facts in your documents to confidently answer this query.
              </p>
            </div>
          )}

          {/* Streamed answer text */}
          <div className="prose max-w-none text-firmiq-text-primary">
            {isStreaming ? (
              <StreamingText text={streamedAnswer} />
            ) : (
              <div className="text-[15px] leading-relaxed text-firmiq-text-primary markdown-body font-serif tracking-wide">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {result?.answer || streamedAnswer}
                </ReactMarkdown>
              </div>
            )}
          </div>

          {/* Metadata */}
          {result && (
            <div className="mt-4 pt-4 border-t border-firmiq-border/50 flex items-center gap-4 text-xs text-firmiq-muted">
              <span>Type: {result.queryType}</span>
              <span>•</span>
              <span>{result.chunksUsed} sources used</span>
              <span>•</span>
              <span>{(result.latencyMs / 1000).toFixed(1)}s</span>
            </div>
          )}
        </div>
      )}

      {/* Source Cards */}
      {result && result.sources.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-firmiq-text-secondary">
            Source Documents ({result.sources.length})
          </h3>
          <div className="flex flex-col space-y-2">
            {result.sources.map((source, i) => (
              <SourceCard key={i} source={source} index={i + 1} />
            ))}
          </div>
          
          <CitationGraph sources={result.sources} />
        </div>
      )}
    </div>
  );
}
