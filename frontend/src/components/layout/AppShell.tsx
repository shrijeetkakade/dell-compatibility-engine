'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import { useUIStore } from '@/store';
import { motion } from 'framer-motion';

export default function AppShell({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 30000,
            retry: 2,
            refetchOnWindowFocus: false,
          },
        },
      })
  );

  const { sidebarCollapsed } = useUIStore();

  return (
    <QueryClientProvider client={queryClient}>
      <div className="flex min-h-screen bg-surface-0">
        <Sidebar />
        <motion.main
          initial={false}
          animate={{ marginLeft: sidebarCollapsed ? 72 : 260 }}
          transition={{ duration: 0.2, ease: 'easeInOut' }}
          className="flex-1 min-w-0"
        >
          <Header />
          <div className="p-6">{children}</div>
        </motion.main>
      </div>
    </QueryClientProvider>
  );
}
