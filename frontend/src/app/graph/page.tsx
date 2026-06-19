'use client';
import { useGraphStats, useBuildGraph } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useState, useEffect } from 'react';
import dynamic from 'next/dynamic';
import { Skeleton } from '@/components/ui/skeleton';

// Dynamically import React Flow to avoid SSR issues
const ReactFlow = dynamic(() => import('reactflow').then(mod => mod.default || mod.ReactFlow), { ssr: false });
import 'reactflow/dist/style.css';

export default function GraphPage() {
  const { data: stats, isLoading } = useGraphStats();
  const buildGraph = useBuildGraph();
  const [nodes, setNodes] = useState<any[]>([]);
  const [edges, setEdges] = useState<any[]>([]);

  useEffect(() => {
    // Mock rendering nodes for demo
    if (stats) {
      setNodes([
        { id: '1', position: { x: 250, y: 50 }, data: { label: 'Latitude 7440' }, className: 'bg-blue-100 border-2 border-blue-500 rounded p-2 text-sm font-bold' },
        { id: '2', position: { x: 100, y: 200 }, data: { label: 'BIOS 1.20' }, className: 'bg-green-100 border-2 border-green-500 rounded p-2 text-sm' },
        { id: '3', position: { x: 400, y: 200 }, data: { label: 'Win 11 24H2' }, className: 'bg-purple-100 border-2 border-purple-500 rounded p-2 text-sm' }
      ]);
      setEdges([
        { id: 'e1-2', source: '1', target: '2', label: 'HAS_BIOS', animated: true },
        { id: 'e1-3', source: '1', target: '3', label: 'SUPPORTED_BY' }
      ]);
    }
  }, [stats]);

  const handleBuild = () => {
    buildGraph.mutate({});
  };

  if (isLoading) return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;

  return (
    <div className="p-8 h-screen flex flex-col space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold tracking-tight">Knowledge Graph</h1>
        <Button onClick={handleBuild} disabled={buildGraph.isPending}>
          {buildGraph.isPending ? 'Building...' : 'Rebuild Graph from Rules'}
        </Button>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle>Total Nodes</CardTitle></CardHeader>
          <CardContent><p className="text-3xl font-bold">{stats?.total_nodes || 0}</p></CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Total Relationships</CardTitle></CardHeader>
          <CardContent><p className="text-3xl font-bold">{stats?.total_relationships || 0}</p></CardContent>
        </Card>
      </div>

      <Card className="flex-1 overflow-hidden shadow-xl border-slate-200 dark:border-slate-800">
        <CardContent className="p-0 h-full w-full">
          {nodes.length > 0 ? (
            <ReactFlow nodes={nodes} edges={edges} fitView />
          ) : (
            <div className="h-full flex items-center justify-center text-slate-500">No graph data loaded</div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
