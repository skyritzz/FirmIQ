import { useLocation } from 'react-router-dom';
import { Bell, User } from 'lucide-react';

const pageTitles: Record<string, string> = {
  '/': 'Legal Query Assistant',
  '/documents': 'Document Library',
  '/analytics': 'Analytics Dashboard',
  '/settings': 'Settings',
};

export default function TopBar() {
  const location = useLocation();
  const title = pageTitles[location.pathname] || 'FirmIQ';

  return (
    <header className="h-14 bg-firmiq-surface/50 backdrop-blur-xl border-b border-firmiq-border flex items-center justify-between px-6">
      <div>
        <h2 className="text-base font-semibold text-firmiq-text-primary">
          {title}
        </h2>
      </div>

      <div className="flex items-center gap-3">
        <button className="btn-ghost p-2 rounded relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-firmiq-accent rounded-full" />
        </button>
        <div className="w-8 h-8 bg-gradient-to-br from-firmiq-accent to-[#DFBE5C] rounded-full flex items-center justify-center">
          <User className="w-4 h-4 text-white" />
        </div>
      </div>
    </header>
  );
}
