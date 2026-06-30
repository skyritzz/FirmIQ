import { Shield, Info } from 'lucide-react';
import { getGroundingColor, getGroundingBgColor } from '../../lib/utils';

interface ConfidenceBarProps {
  score: number;
}

export default function ConfidenceBar({ score }: ConfidenceBarProps) {
  const percentage = Math.round(score * 100);
  const colorClass = getGroundingColor(score);
  const bgColorClass = getGroundingBgColor(score);

  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded border ${bgColorClass}`}>
      <Shield className={`w-4 h-4 ${colorClass}`} />
      <span className={`text-sm font-semibold ${colorClass}`}>
        {percentage}% Grounded
      </span>
      <div className="group relative">
        <Info className="w-3.5 h-3.5 text-firmiq-muted cursor-help" />
        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-firmiq-surface border border-firmiq-border rounded text-xs text-firmiq-text-secondary w-56 opacity-0 pointer-events-none group-hover:opacity-100 group-hover:pointer-events-auto transition-opacity duration-200 shadow-xl z-50">
          This score measures how much of this answer is directly supported by your documents.
        </div>
      </div>
    </div>
  );
}
