import { FileText, MapPin, CheckCircle2 } from 'lucide-react';
import type { Source } from '../../store/queryStore';

interface SourceCardProps {
  source: Source;
  index: number;
}

export default function SourceCard({ source, index }: SourceCardProps) {
  return (
    <div className="group relative overflow-hidden bg-white p-5 rounded-2xl border border-firmiq-border shadow-sm transition-all duration-300 hover:shadow-md hover:border-firmiq-accent/40 cursor-pointer mb-3">
      {/* Decorative left accent line on hover */}
      <div className="absolute left-0 top-0 bottom-0 w-1 bg-firmiq-accent transform -translate-x-full group-hover:translate-x-0 transition-transform duration-300 ease-out" />
      
      <div className="flex flex-col gap-4">
        {/* Header Row */}
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-start gap-3.5">
            {/* Citation Number / Rank */}
            <div 
              className="flex items-center justify-center w-8 h-8 rounded-lg bg-firmiq-accent/10 text-firmiq-accent font-bold font-mono text-sm border border-firmiq-accent/20 shadow-sm flex-shrink-0 mt-0.5"
              title={`Rank ${index} in retrieved pool`}
            >
              {index}
            </div>
            
            {/* Document Info */}
            <div className="min-w-0">
              <h4 
                className="text-base font-bold text-firmiq-text-primary font-serif leading-snug group-hover:text-firmiq-accent transition-colors truncate max-w-[280px] md:max-w-[500px]" 
                title={source.filename}
              >
                {source.filename}
              </h4>
              <div className="flex items-center flex-wrap gap-2 mt-1.5 text-[11px] text-firmiq-muted font-bold uppercase tracking-wider">
                <div className="flex items-center gap-1">
                  <FileText className="w-3 h-3" />
                  <span>Document</span>
                </div>
                {source.page && (
                  <>
                    <span className="w-1 h-1 rounded-full bg-firmiq-border" />
                    <div className="flex items-center gap-1">
                      <MapPin className="w-3 h-3" />
                      <span>Page {source.page}</span>
                    </div>
                  </>
                )}
                {source.section && (
                  <>
                    <span className="w-1 h-1 rounded-full bg-firmiq-border" />
                    <span className="text-firmiq-accent/80">§ {source.section}</span>
                  </>
                )}
              </div>
            </div>
          </div>
          
          {/* Relevance Badge */}
          <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border shadow-sm flex-shrink-0 ${
            source.score >= 0.80 
              ? 'bg-emerald-50 border-emerald-200 text-emerald-700' 
              : source.score >= 0.40 
              ? 'bg-amber-50 border-amber-200 text-amber-700' 
              : 'bg-firmiq-border/30 border-firmiq-border text-firmiq-text-secondary'
          }`}>
            <CheckCircle2 className={`w-3.5 h-3.5 ${
              source.score >= 0.80 ? 'text-emerald-500' : source.score >= 0.40 ? 'text-amber-500' : 'text-firmiq-muted'
            }`} />
            <span className="text-[11px] font-bold tracking-wide uppercase">
              {source.score >= 0.80 ? 'High Relevance' : source.score >= 0.40 ? 'Medium Relevance' : 'Low Relevance'}
            </span>
          </div>
        </div>

        {/* Excerpt Quote */}
        <div className="relative pl-4 border-l-2 border-firmiq-border group-hover:border-firmiq-accent/30 transition-colors ml-11">
          <p className="text-[13px] leading-relaxed text-firmiq-text-secondary line-clamp-3 italic font-serif">
            "{source.chunk_text.replace(/\n/g, ' ').trim()}"
          </p>
        </div>
      </div>
    </div>
  );
}
