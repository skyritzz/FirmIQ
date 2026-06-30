import { useNavigate, useLocation } from 'react-router-dom';
import {
  Search,
  FileText,
  BarChart3,
  Settings,
  Plus,
  Scale,
  Clock,
} from 'lucide-react';
import { useQueryStore } from '../../store/queryStore';

const navItems = [
  { path: '/', icon: Search, label: 'Query' },
  { path: '/documents', icon: FileText, label: 'Documents' },
  { path: '/analytics', icon: BarChart3, label: 'Analytics' },
];

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();
  const { queryHistory, setCurrentQuery, resetQuery } = useQueryStore();

  return (
    <aside className="w-60 bg-firmiq-sidebar border-r border-firmiq-border flex flex-col h-full">
      {/* Logo */}
      <div className="p-5 border-b border-firmiq-border">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 bg-firmiq-accent/20 rounded border border-firmiq-accent/30 flex items-center justify-center shadow-lg shadow-firmiq-accent/20">
            <Scale className="w-5 h-5 text-firmiq-accent" />
          </div>
          <div>
            <h1 className="text-lg font-bold font-serif gradient-text">FirmIQ</h1>
            <p className="text-[10px] text-firmiq-text-secondary tracking-wider uppercase">
              Legal Intelligence
            </p>
          </div>
        </div>
      </div>

      {/* New Query Button */}
      <div className="p-4">
        <button
          onClick={() => {
            navigate('/');
            setCurrentQuery('');
            resetQuery();
          }}
          className="btn-primary w-full flex items-center justify-center gap-2 py-2.5"
        >
          <Plus className="w-4 h-4" />
          New Query
        </button>
      </div>

      {/* Navigation */}
      <nav className="px-3 space-y-1">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.path}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-firmiq-accent/10 text-firmiq-accent border border-firmiq-accent/20'
                  : 'text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-white/5'
              }`}
            >
              <item.icon className="w-4 h-4" />
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* Query History */}
      {queryHistory.length > 0 && (
        <div className="mt-6 px-3 flex-1 overflow-hidden">
          <h3 className="text-xs font-semibold text-firmiq-muted uppercase tracking-wider px-3 mb-2">
            Recent Queries
          </h3>
          <div className="space-y-0.5 overflow-y-auto max-h-[300px]">
            {queryHistory.map((item, i) => (
              <button
                key={i}
                onClick={() => {
                  navigate('/');
                  setCurrentQuery(item.query);
                }}
                className="w-full text-left px-3 py-2 rounded text-xs text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-white/5 transition-all duration-200 flex items-start gap-2 group"
              >
                <Clock className="w-3 h-3 mt-0.5 flex-shrink-0 opacity-50 group-hover:opacity-100" />
                <span className="line-clamp-2">{item.query}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Settings (Bottom) */}
      <div className="mt-auto p-3 border-t border-firmiq-border">
        <button
          onClick={() => navigate('/settings')}
          className={`w-full flex items-center gap-3 px-3 py-2.5 rounded text-sm font-medium transition-all duration-200 ${
            location.pathname === '/settings'
              ? 'bg-firmiq-accent/10 text-firmiq-accent'
              : 'text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-white/5'
          }`}
        >
          <Settings className="w-4 h-4" />
          Settings
        </button>
      </div>
    </aside>
  );
}
