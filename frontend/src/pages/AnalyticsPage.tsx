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
} from 'recharts';
import { useAnalytics } from '../hooks/useAnalytics';
import { PageLoader, ErrorState } from '../components/shared/LoadingStates';
import { formatLatency } from '../lib/utils';

// Premium legal palette: Burgundy, Deep Gold, Emerald, Navy, Warm Slate
const COLORS = ['#7F1D1D', '#B45309', '#059669', '#1E3A8A', '#475569'];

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
      color: 'text-blue-700',
      bgColor: 'bg-blue-700/10',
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

  const CustomTooltip = ({ active, payload, label, suffix = '' }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white border border-firmiq-border p-3 rounded-lg shadow-lg">
          <p className="text-xs font-semibold text-firmiq-text-secondary mb-1">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} className="text-sm font-bold" style={{ color: entry.color || entry.fill }}>
              {entry.name === 'count' ? 'Queries' : entry.name === 'avg_score' ? 'Score' : entry.name}: {entry.value}{suffix}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-8 animate-fade-in pb-12 max-w-[1400px] mx-auto pt-6">
      {/* Header */}
      <div className="flex items-center justify-between px-2">
        <div>
          <h1 className="text-2xl font-bold text-firmiq-text-primary font-serif tracking-tight">Platform Analytics</h1>
          <p className="text-sm text-firmiq-text-secondary mt-1">Real-time metrics and intelligence retrieval performance.</p>
        </div>
        <button onClick={refresh} className="btn-ghost flex items-center gap-2 text-sm">
          <RefreshCw className="w-4 h-4" />
          Refresh Data
        </button>
      </div>

      {/* KPI Cards (Editorial Dashboard) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-0 border border-firmiq-border bg-white shadow-sm mb-8">
        {kpiCards.map((card, index) => (
          <div key={card.label} className={`p-8 flex flex-col justify-between ${index !== kpiCards.length - 1 ? 'border-b sm:border-b-0 sm:border-r border-firmiq-border' : ''} hover:bg-firmiq-bg transition-colors duration-300`}>
            <div className="flex items-center gap-3 mb-4">
              <card.icon className={`w-5 h-5 ${card.color}`} />
              <p className="text-[11px] font-bold text-firmiq-muted uppercase tracking-widest">{card.label}</p>
            </div>
            <div>
              <p className="text-3xl font-serif font-bold text-firmiq-text-primary">{card.value}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Queries per Day */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-bold text-firmiq-text-primary mb-6 font-serif">Queries per Day</h3>
          <ResponsiveContainer width="100%" height={280}>
            <AreaChart data={queriesPerDay} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} tickFormatter={(v) => v.slice(5)} />
              <YAxis tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <defs>
                <linearGradient id="colorQueries" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#7F1D1D" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#7F1D1D" stopOpacity={0} />
                </linearGradient>
              </defs>
              <Area type="monotone" dataKey="count" stroke="#7F1D1D" fillOpacity={1} fill="url(#colorQueries)" strokeWidth={3} activeDot={{ r: 6, fill: '#7F1D1D', stroke: '#fff', strokeWidth: 2 }} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Grounding Score Over Time */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-bold text-firmiq-text-primary mb-6 font-serif">Average Grounding Score</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={groundingOverTime} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} tickFormatter={(v) => v.slice(5)} />
              <YAxis tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
              <Tooltip content={<CustomTooltip suffix="%" />} formatter={(v: number) => (v * 100).toFixed(1)} />
              <Line type="monotone" dataKey="avg_score" stroke="#059669" strokeWidth={3} dot={{ fill: '#059669', r: 4, strokeWidth: 0 }} activeDot={{ r: 6, fill: '#059669', stroke: '#fff', strokeWidth: 2 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Doc Type Distribution */}
        <div className="glass-card p-6 flex flex-col">
          <h3 className="text-sm font-bold text-firmiq-text-primary mb-2 font-serif">Document Categories</h3>
          <div className="flex-1 min-h-[240px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={docDistribution} cx="50%" cy="50%" innerRadius={60} outerRadius={85} paddingAngle={2} dataKey="count" nameKey="doc_type" stroke="none">
                  {docDistribution.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          {/* Custom Legend */}
          <div className="flex flex-wrap gap-3 justify-center mt-2">
            {docDistribution.map((entry, i) => (
              <div key={i} className="flex items-center gap-1.5 text-xs text-firmiq-text-secondary font-medium">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                {entry.doc_type}
              </div>
            ))}
          </div>
        </div>

        {/* Top Queried Documents */}
        <div className="glass-card p-6 lg:col-span-1">
          <h3 className="text-sm font-bold text-firmiq-text-primary mb-6 font-serif">Most Queried Documents</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={topDocuments} layout="vertical" margin={{ top: 0, right: 10, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E5E7EB" />
              <XAxis type="number" tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="filename" tick={{ fontSize: 10, fill: '#4B5563', fontWeight: 500 }} width={110} tickLine={false} axisLine={false} tickFormatter={(v) => (v.length > 15 ? v.slice(0, 15) + '...' : v)} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="query_count" fill="#7F1D1D" radius={[0, 4, 4, 0]} barSize={16} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Latency Distribution */}
        <div className="glass-card p-6 lg:col-span-1">
          <h3 className="text-sm font-bold text-firmiq-text-primary mb-6 font-serif">Latency Distribution</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={latencyDistribution} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
              <XAxis dataKey="range" tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} />
              <YAxis tick={{ fontSize: 11, fill: '#6B7280' }} tickLine={false} axisLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="count" fill="#B45309" radius={[4, 4, 0, 0]} barSize={24} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
