'use client';

import { Bell, Search, Command } from 'lucide-react';
import { usePathname } from 'next/navigation';

const pageTitles: Record<string, { title: string; subtitle: string }> = {
  '/dashboard': { title: 'Dashboard', subtitle: 'Executive overview of compliance posture' },
  '/devices': { title: 'Device Inventory', subtitle: 'Manage and monitor endpoint fleet' },
  '/documents': { title: 'Document Center', subtitle: 'Upload and process compatibility documents' },
  '/compliance': { title: 'Compliance Center', subtitle: 'Violations, rules, and audit trail' },
  '/remediation': { title: 'AI Remediation', subtitle: 'AI-powered compliance assistance' },
  '/simulator': { title: 'Upgrade Simulator', subtitle: 'What-if scenario planning' },
  '/graph': { title: 'Knowledge Graph', subtitle: 'Compatibility relationship explorer' },
};

export default function Header() {
  const pathname = usePathname();
  const pageInfo = pageTitles[pathname || ''] || { title: 'Dell Compatibility Engine', subtitle: '' };

  return (
    <header className="h-16 border-b border-white/[0.06] bg-surface-0/80 backdrop-blur-xl flex items-center justify-between px-6 sticky top-0 z-30">
      <div>
        <h2 className="text-base font-semibold text-white">{pageInfo.title}</h2>
        <p className="text-xs text-white/30">{pageInfo.subtitle}</p>
      </div>

      <div className="flex items-center gap-3">
        {/* Search */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/20" />
          <input
            type="text"
            placeholder="Search devices, rules, violations..."
            className="input-field pl-10 pr-20 w-80 text-xs"
          />
          <kbd className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-white/[0.06] text-[10px] text-white/30 font-mono">
            <Command className="w-2.5 h-2.5" />K
          </kbd>
        </div>

        {/* Notifications */}
        <button className="relative p-2.5 rounded-lg hover:bg-white/[0.04] text-white/40 hover:text-white transition-colors">
          <Bell className="w-[18px] h-[18px]" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-red-500 animate-pulse" />
        </button>

        {/* Status Indicator */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-xs font-medium text-emerald-400">System Online</span>
        </div>
      </div>
    </header>
  );
}
