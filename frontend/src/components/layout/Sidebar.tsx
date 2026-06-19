'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { useUIStore, useAuthStore } from '@/store';
import {
  LayoutDashboard,
  Monitor,
  FileText,
  ShieldCheck,
  Wrench,
  FlaskConical,
  GitBranch,
  ChevronLeft,
  ChevronRight,
  LogOut,
  Bell,
  Search,
  Cpu,
} from 'lucide-react';

const navItems = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/devices', label: 'Device Inventory', icon: Monitor },
  { href: '/documents', label: 'Document Center', icon: FileText },
  { href: '/compliance', label: 'Compliance Center', icon: ShieldCheck },
  { href: '/remediation', label: 'AI Remediation', icon: Wrench },
  { href: '/simulator', label: 'Upgrade Simulator', icon: FlaskConical },
  { href: '/graph', label: 'Knowledge Graph', icon: GitBranch },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { sidebarCollapsed, collapseSidebar, expandSidebar } = useUIStore();
  const { user, logout } = useAuthStore();

  return (
    <motion.aside
      initial={false}
      animate={{ width: sidebarCollapsed ? 72 : 260 }}
      transition={{ duration: 0.2, ease: 'easeInOut' }}
      className="fixed left-0 top-0 bottom-0 z-40 flex flex-col bg-surface-1 border-r border-white/[0.06]"
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 h-16 border-b border-white/[0.06]">
        <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-brand-500 to-accent-cyan flex items-center justify-center flex-shrink-0">
          <Cpu className="w-5 h-5 text-white" />
        </div>
        <AnimatePresence>
          {!sidebarCollapsed && (
            <motion.div
              initial={{ opacity: 0, width: 0 }}
              animate={{ opacity: 1, width: 'auto' }}
              exit={{ opacity: 0, width: 0 }}
              className="overflow-hidden whitespace-nowrap"
            >
              <h1 className="text-sm font-bold text-white tracking-tight">Dell Compatibility</h1>
              <p className="text-[10px] text-white/30 font-medium">Intelligence Engine</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const isActive = pathname === item.href || pathname?.startsWith(item.href + '/');
          const Icon = item.icon;
          return (
            <Link key={item.href} href={item.href}>
              <div
                className={`nav-link ${isActive ? 'active' : ''} ${
                  sidebarCollapsed ? 'justify-center px-0' : ''
                }`}
                title={sidebarCollapsed ? item.label : undefined}
              >
                <Icon className={`w-[18px] h-[18px] flex-shrink-0 ${isActive ? 'text-brand-400' : ''}`} />
                <AnimatePresence>
                  {!sidebarCollapsed && (
                    <motion.span
                      initial={{ opacity: 0, width: 0 }}
                      animate={{ opacity: 1, width: 'auto' }}
                      exit={{ opacity: 0, width: 0 }}
                      className="overflow-hidden whitespace-nowrap"
                    >
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </div>
            </Link>
          );
        })}
      </nav>

      {/* Collapse Toggle */}
      <div className="px-3 py-2 border-t border-white/[0.06]">
        <button
          onClick={() => (sidebarCollapsed ? expandSidebar() : collapseSidebar())}
          className="btn-ghost w-full justify-center"
        >
          {sidebarCollapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>

      {/* User */}
      <div className="px-3 py-3 border-t border-white/[0.06]">
        <div className={`flex items-center gap-3 ${sidebarCollapsed ? 'justify-center' : ''}`}>
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-400 to-accent-violet flex items-center justify-center flex-shrink-0 text-xs font-bold">
            {user?.full_name?.charAt(0) || 'A'}
          </div>
          <AnimatePresence>
            {!sidebarCollapsed && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex-1 min-w-0"
              >
                <p className="text-sm font-medium text-white truncate">{user?.full_name || 'Admin'}</p>
                <p className="text-[11px] text-white/30 truncate">{user?.email || 'admin@dell.com'}</p>
              </motion.div>
            )}
          </AnimatePresence>
          {!sidebarCollapsed && (
            <button onClick={logout} className="p-1.5 rounded-lg hover:bg-white/[0.06] text-white/30 hover:text-white/60 transition-colors">
              <LogOut className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </motion.aside>
  );
}
