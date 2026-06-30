import { FileText, Search, Shield, Clock, RefreshCw } from 'lucide-react';
import {
  AreaChart,
  Area,
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import { useAnalytics } from '../hooks/useAnalytics';
import { PageLoader, ErrorState } from '../components/shared/LoadingStates';
import { formatLatency } from '../lib/utils';

const COLORS = ['#6366F1', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'];

export default function AnalyticsPage() {
  const {
    kpis,
    queriesPerDay,
    docDistribution,
    groundingOverTime,
    latencyDistribution,
    topDocuments,
    loading,
    error,
    refresh,
  } = useAnalytics();

  if (loading) return <PageLoader text="Loading analytics..." />;
  if (error) return <ErrorState message={error} onRetry={refresh} />;

  const kpiCards = [
    {
      label: 'Total Documents',
      value: kpis?.total_documents ?? 0,
      icon: FileText,
      color: 'text-firmiq-accent',
      bgColor: 'bg-firmiq-accent/10',
    },
    {
      label: 'Total Queries',
      value: kpis?.total_queries ?? 0,
      icon: Search,
      color: 'text-purple-400',
      bgColor: 'bg-purple-400/10',
    },
    {
      label: 'Avg Grounding Score',
      value: `${Math.round((kpis?.avg_grounding_score ?? 0) * 100)}%`,
      icon: Shield,
      color: 'text-firmiq-success',
      bgColor: 'bg-firmiq-success/10',
    },
    {
      label: 'Avg Latency',
      value: formatLatency(kpis?.avg_latency_ms ?? 0),
      icon: Clock,
      color: 'text-firmiq-warning',
      bgColor: 'bg-firmiq-warning/10',
    },
  ];

  const tooltipStyle = {
    contentStyle: {
      backgroundColor: '#1A1F2E',
      border: '1px solid #1F2937',
      borderRadius: '8px',
      color: '#F9FAFB',
      fontSize: '12px',
    },
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div />
        <button onClick={refresh} className="btn-ghost flex items-center gap-2 text-xs">
          <RefreshCw className="w-3.5 h-3.5" />
          Refresh
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpiCards.map((card) => (
          <div key={card.label} className="glass-card p-5">
            <div className="flex items-center gap-3 mb-3">
              <div className={`w-9 h-9 ${card.bgColor} rounded flex items-center justify-center`}>
                <card.icon className={`w-4.5 h-4.5 ${card.color}`} />
              </div>
            </div>
            <p className="text-2xl font-bold text-firmiq-text-primary">{card.value}</p>
            <p className="text-xs text-firmiq-muted mt-1">{card.label}</p>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Queries per Day */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-firmiq-text-primary mb-4">
            Queries per Day
          </h3>
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={queriesPerDay}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis
                dataKey="date"
                tick={{ fontSize: 10, fill: '#6B7280' }}
                tickFormatter={(v) => v.slice(5)}
              />
              <YAxis tick={{ fontSize: 10, fill: '#6B7280' }} />
              <Tooltip {...tooltipStyle} />
              <defs>
                <linearGradient id="colorQueries" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366F1" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#6366F1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <Area
                type="monotone"
                dataKey="count"
                stroke="#6366F1"
                fillOpacity={1}
                fill="url(#colorQueries)"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Grounding Score Over Time */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-firmiq-text-primary mb-4">
            Avg Grounding Score Over Time
          </h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={groundingOverTime}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis
                dataKey="date"
                tick={{ fontSize: 10, fill: '#6B7280' }}
                tickFormatter={(v) => v.slice(5)}
              />
              <YAxis
                tick={{ fontSize: 10, fill: '#6B7280' }}
                domain={[0, 1]}
                tickFormatter={(v) => `${(v * 100).toFixed(0)}%`}
              />
              <Tooltip
                {...tooltipStyle}
                formatter={(v: number) => [`${(v * 100).toFixed(1)}%`, 'Score']}
              />
              <Line
                type="monotone"
                dataKey="avg_score"
                stroke="#10B981"
                strokeWidth={2}
                dot={{ fill: '#10B981', r: 3 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Doc Type Distribution */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-firmiq-text-primary mb-4">
            Document Types
          </h3>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie
                data={docDistribution}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={80}
                paddingAngle={5}
                dataKey="count"
                nameKey="doc_type"
                label={({ doc_type, count }) => `${doc_type} (${count})`}
                labelLine={{ stroke: '#374151' }}
              >
                {docDistribution.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip {...tooltipStyle} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Top Queried Documents */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-firmiq-text-primary mb-4">
            Most Queried Documents
          </h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={topDocuments} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis type="number" tick={{ fontSize: 10, fill: '#6B7280' }} />
              <YAxis
                type="category"
                dataKey="filename"
                tick={{ fontSize: 9, fill: '#6B7280' }}
                width={120}
                tickFormatter={(v) => (v.length > 18 ? v.slice(0, 18) + '...' : v)}
              />
              <Tooltip {...tooltipStyle} />
              <Bar dataKey="query_count" fill="#6366F1" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Latency Distribution */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-firmiq-text-primary mb-4">
            Query Latency Distribution
          </h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={latencyDistribution}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis dataKey="range" tick={{ fontSize: 10, fill: '#6B7280' }} />
              <YAxis tick={{ fontSize: 10, fill: '#6B7280' }} />
              <Tooltip {...tooltipStyle} />
              <Bar dataKey="count" fill="#F59E0B" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
