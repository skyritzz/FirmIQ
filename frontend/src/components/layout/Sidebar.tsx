import { useNavigate, useLocation } from 'react-router-dom';
import {
  Search,
  FileText,
  BarChart3,
  Settings,
  Plus,
  Scale,
  Clock,
  Table,
} from 'lucide-react';
import { useQueryStore } from '../../store/queryStore';

const navItems = [
  { path: '/', icon: Search, label: 'Query' },
  { path: '/documents', icon: FileText, label: 'Documents' },
  { path: '/extract', icon: Table, label: 'Extraction' },
  { path: '/analytics', icon: BarChart3, label: 'Analytics' },
];

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();
  const { queryHistory, setCurrentQuery, resetQuery } = useQueryStore();

  return (
    <aside className="w-56 bg-firmiq-sidebar border-r border-firmiq-border flex flex-col h-full shadow-sm z-10">
      {/* Logo */}
      <div className="p-4 border-b border-firmiq-border bg-firmiq-bg">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-white rounded-lg border border-firmiq-border flex items-center justify-center shadow-sm">
            <Scale className="w-4 h-4 text-firmiq-accent" />
          </div>
          <div>
            <h1 className="text-[17px] font-bold font-serif text-firmiq-text-primary tracking-tight">FirmIQ</h1>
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
          className="btn-primary w-full flex items-center justify-center gap-2 py-2"
        >
          <Plus className="w-4 h-4" />
          <span className="text-sm font-semibold">New Query</span>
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
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-white text-firmiq-accent border border-firmiq-border shadow-sm'
                  : 'text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-firmiq-border/40'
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
          <h3 className="text-[10px] font-bold text-firmiq-muted uppercase tracking-wider px-3 mb-2 flex items-center gap-2">
            <Clock className="w-3 h-3" /> Recent Queries
          </h3>
          <div className="space-y-0.5 overflow-y-auto max-h-[300px] px-1">
            {queryHistory.map((item, i) => (
              <button
                key={i}
                onClick={() => {
                  navigate('/');
                  setCurrentQuery(item.query);
                }}
                className="w-full text-left px-2 py-1.5 rounded-lg text-xs text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-firmiq-border/40 transition-all duration-200 truncate"
                title={item.query}
              >
                {item.query}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Settings (Bottom) */}
      <div className="mt-auto p-3 border-t border-firmiq-border bg-firmiq-bg">
        <button
          onClick={() => navigate('/settings')}
          className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
            location.pathname === '/settings'
              ? 'bg-white text-firmiq-accent border border-firmiq-border shadow-sm'
              : 'text-firmiq-text-secondary hover:text-firmiq-text-primary hover:bg-firmiq-border/40'
          }`}
        >
          <Settings className="w-4 h-4" />
          Settings
        </button>
      </div>
    </aside>
  );
}
