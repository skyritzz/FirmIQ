import { Loader2, FileSearch, Brain, Sparkles } from 'lucide-react';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  text?: string;
}

export function LoadingSpinner({ size = 'md', text }: LoadingSpinnerProps) {
  const sizeMap = { sm: 'w-4 h-4', md: 'w-6 h-6', lg: 'w-8 h-8' };

  return (
    <div className="flex items-center justify-center gap-3">
      <Loader2 className={`${sizeMap[size]} text-firmiq-accent animate-spin`} />
      {text && <span className="text-sm text-firmiq-text-secondary">{text}</span>}
    </div>
  );
}

export function PageLoader({ text = 'Loading...' }: { text?: string }) {
  return (
    <div className="flex flex-col items-center justify-center h-64 gap-4">
      <div className="relative">
        <div className="w-12 h-12 border-2 border-firmiq-border rounded-full animate-spin border-t-firmiq-accent" />
        <Sparkles className="w-5 h-5 text-firmiq-accent absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
      </div>
      <p className="text-sm text-firmiq-text-secondary">{text}</p>
    </div>
  );
}

export function EmptyState({
  icon: Icon = FileSearch,
  title,
  description,
}: {
  icon?: React.ElementType;
  title: string;
  description: string;
}) {
  return (
    <div className="flex flex-col items-center justify-center h-48 gap-3 text-center">
      <div className="w-12 h-12 bg-firmiq-surface rounded flex items-center justify-center border border-firmiq-border">
        <Icon className="w-6 h-6 text-firmiq-muted" />
      </div>
      <h3 className="text-sm font-medium text-firmiq-text-primary">{title}</h3>
      <p className="text-xs text-firmiq-muted max-w-xs">{description}</p>
    </div>
  );
}

export function ErrorState({
  message,
  onRetry,
}: {
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div className="flex flex-col items-center justify-center h-48 gap-3 text-center">
      <div className="w-12 h-12 bg-firmiq-danger/10 rounded flex items-center justify-center border border-firmiq-danger/20">
        <span className="text-xl">⚠️</span>
      </div>
      <p className="text-sm text-firmiq-text-secondary">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="btn-primary text-xs px-3 py-1.5">
          Try Again
        </button>
      )}
    </div>
  );
}
