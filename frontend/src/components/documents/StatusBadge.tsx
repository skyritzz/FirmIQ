interface StatusBadgeProps {
  status: string;
}

const statusConfig: Record<string, { label: string; classes: string }> = {
  pending: {
    label: 'Pending',
    classes: 'bg-gray-500/15 text-gray-400 border-gray-500/20',
  },
  processing: {
    label: 'Processing',
    classes: 'bg-firmiq-warning/15 text-firmiq-warning border-firmiq-warning/20 animate-pulse',
  },
  ready: {
    label: 'Ready',
    classes: 'bg-firmiq-success/15 text-firmiq-success border-firmiq-success/20',
  },
  partial: {
    label: 'Partial',
    classes: 'bg-amber-500/15 text-amber-600 border-amber-500/20',
  },
  failed: {
    label: 'Failed',
    classes: 'bg-firmiq-danger/15 text-firmiq-danger border-firmiq-danger/20',
  },
};

export default function StatusBadge({ status }: StatusBadgeProps) {
  const config = statusConfig[status] || statusConfig.pending;

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded text-xs font-medium border ${config.classes}`}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          status === 'ready'
            ? 'bg-firmiq-success'
            : status === 'processing'
            ? 'bg-firmiq-warning'
            : status === 'partial'
            ? 'bg-amber-500'
            : status === 'failed'
            ? 'bg-firmiq-danger'
            : 'bg-gray-500'
        }`}
      />
      {config.label}
    </span>
  );
}
