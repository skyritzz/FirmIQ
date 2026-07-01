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
    <header className="h-16 bg-firmiq-surface border-b border-firmiq-border flex items-center justify-between px-8 z-10 shadow-sm relative">
      <div>
        <h2 className="text-lg font-bold text-firmiq-text-primary font-serif tracking-wide">
          {title}
        </h2>
      </div>

      <div className="flex items-center gap-4">
        <button className="p-2 rounded-lg text-firmiq-text-secondary hover:text-firmiq-accent hover:bg-firmiq-accent/5 transition-colors relative">
          <Bell className="w-5 h-5" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-firmiq-accent rounded-full shadow-[0_0_4px_rgba(127,29,29,0.5)] border-2 border-firmiq-surface" />
        </button>
        <div className="w-9 h-9 bg-white border border-firmiq-border shadow-sm rounded-full flex items-center justify-center cursor-pointer hover:border-firmiq-accent transition-colors">
          <User className="w-4 h-4 text-firmiq-accent" />
        </div>
      </div>
    </header>
  );
}
