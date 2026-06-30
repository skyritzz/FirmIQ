import { FileText, MapPin } from 'lucide-react';
import type { Source } from '../../store/queryStore';
import { truncate } from '../../lib/utils';

interface SourceCardProps {
  source: Source;
  index: number;
}

export default function SourceCard({ source, index }: SourceCardProps) {
  return (
    <div className="glass-card-hover p-3 group flex items-center justify-between gap-4">
      {/* Index Badge & Details */}
      <div className="flex items-center gap-3 min-w-[200px]">
        {/* Index Badge */}
        <div className="w-6 h-6 bg-firmiq-accent/15 rounded flex items-center justify-center flex-shrink-0 border border-firmiq-accent/20">
          <span className="text-xs font-mono font-bold text-firmiq-accent">
            {index}
          </span>
        </div>

        {/* Filename & Section */}
        <div className="flex flex-col min-w-0">
          <div className="flex items-center gap-1.5">
            <FileText className="w-3.5 h-3.5 text-firmiq-accent flex-shrink-0" />
            <span className="text-sm font-medium text-firmiq-text-primary truncate">
              {source.filename}
            </span>
          </div>
          <div className="flex items-center gap-2 text-[10px] text-firmiq-muted mt-0.5">
            {source.page && (
              <span className="flex items-center gap-1">
                <MapPin className="w-2.5 h-2.5" />
                Page {source.page}
              </span>
            )}
            <span>§ {source.section}</span>
          </div>
        </div>
      </div>

      {/* Chunk excerpt */}
      <p className="hidden md:block flex-1 text-xs text-firmiq-text-secondary truncate px-4 border-l border-firmiq-border">
        {source.chunk_text.replace(/\n/g, ' ')}
      </p>

      {/* Score */}
      <div className="flex items-center gap-2 flex-shrink-0 w-24">
        <div className="flex-1 h-1 bg-firmiq-border rounded-sm overflow-hidden">
          <div
            className="h-full bg-firmiq-accent rounded-sm transition-all duration-500"
            style={{ width: `${Math.min(source.score * 100, 100)}%` }}
          />
        </div>
        <span className="text-[10px] text-firmiq-muted font-mono w-6 text-right">
          {(source.score * 100).toFixed(0)}%
        </span>
      </div>
    </div>
  );
}
