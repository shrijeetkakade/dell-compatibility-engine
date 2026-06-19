'use client';

import { motion } from 'framer-motion';
import { cn } from '@/lib/utils';
import { LucideIcon } from 'lucide-react';

// ─── Stat Card ──────────────────────────────────────────

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  color: string;
  trend?: { value: string; positive: boolean };
}

export function StatCard({ title, value, subtitle, icon: Icon, color, trend }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`stat-card ${color}`}
    >
      <div className="relative z-10">
        <div className="flex items-center justify-between mb-4">
          <div className={`p-2 rounded-lg bg-current/10`}>
            <Icon className="w-5 h-5" />
          </div>
          {trend && (
            <span className={cn('text-xs', trend.positive ? 'text-emerald-400' : 'text-red-400')}>
              {trend.value}
            </span>
          )}
        </div>
        <p className="kpi-value">{value}</p>
        <p className="text-sm text-white/30 mt-1">{title}</p>
        {subtitle && <p className="text-xs text-white/20 mt-0.5">{subtitle}</p>}
      </div>
    </motion.div>
  );
}

// ─── Badge ──────────────────────────────────────────────

interface BadgeProps {
  children: React.ReactNode;
  variant?: 'critical' | 'high' | 'medium' | 'low' | 'success' | 'warning' | 'info';
  className?: string;
}

export function Badge({ children, variant = 'info', className }: BadgeProps) {
  const variantClasses: Record<string, string> = {
    critical: 'badge-critical',
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
    success: 'badge-success',
    warning: 'badge-warning',
    info: 'badge-info',
  };
  return (
    <span className={cn(variantClasses[variant], className)}>{children}</span>
  );
}

// ─── Card ───────────────────────────────────────────────

interface CardProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
  glow?: boolean;
}

export function Card({ children, className, hover = false, glow = false }: CardProps) {
  return (
    <div className={cn(
      hover ? 'glass-card-hover' : 'glass-card',
      glow && 'glow-border',
      className
    )}>
      {children}
    </div>
  );
}

// ─── Loading Skeleton ───────────────────────────────────

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('bg-white/[0.04] rounded-lg shimmer', className)} />;
}

// ─── Empty State ────────────────────────────────────────

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  action?: React.ReactNode;
}

export function EmptyState({ icon: Icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <Icon className="w-12 h-12 text-white/10 mb-4" />
      <h3 className="text-sm font-medium text-white/40 mb-1">{title}</h3>
      <p className="text-xs text-white/20 max-w-sm">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

// ─── Progress Bar ───────────────────────────────────────

interface ProgressBarProps {
  value: number;
  max?: number;
  color?: string;
  size?: 'sm' | 'md';
  showLabel?: boolean;
}

export function ProgressBar({ value, max = 100, color = 'bg-brand-500', size = 'sm', showLabel }: ProgressBarProps) {
  const percent = Math.min((value / max) * 100, 100);
  return (
    <div className="flex items-center gap-2">
      <div className={cn('flex-1 rounded-full bg-white/[0.06] overflow-hidden', size === 'sm' ? 'h-1.5' : 'h-2.5')}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
          className={cn('h-full rounded-full', color)}
        />
      </div>
      {showLabel && <span className="text-xs text-white/40 font-mono w-10 text-right">{percent.toFixed(0)}%</span>}
    </div>
  );
}
