'use client';
import { useSimulations, useCreateSimulation } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';

export default function SimulatorPage() {
  const { data, isLoading } = useSimulations();
  const simulations = data?.items || [];
  const createSimulation = useCreateSimulation();

  const handleSimulate = () => {
    createSimulation.mutate({
      name: "Windows 11 24H2 Fleet Upgrade",
      target_state: { "os": "Windows 11 24H2" },
      device_ids: [] // Empty implies global
    });
  };

  if (isLoading) return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold tracking-tight">Upgrade Simulator</h1>
        <Button onClick={handleSimulate} disabled={createSimulation.isPending}>
          {createSimulation.isPending ? 'Simulating...' : 'Run Fleet Simulation: Win 11 24H2'}
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {simulations.map((sim: any) => (
          <Card key={sim.id} className="shadow-lg border-blue-200 dark:border-blue-900">
            <CardHeader className="bg-blue-50 dark:bg-blue-950/20">
              <CardTitle>{sim.name}</CardTitle>
              <p className="text-sm text-slate-500">Status: {sim.status}</p>
            </CardHeader>
            <CardContent className="p-6">
              <div className="space-y-4">
                <div className="flex justify-between border-b pb-2">
                  <span className="font-semibold text-slate-600">Affected Devices</span>
                  <span className="font-bold">{sim.result_summary?.affected_devices_count || 0}</span>
                </div>
                <div className="flex justify-between border-b pb-2">
                  <span className="font-semibold text-slate-600">Predicted Conflicts</span>
                  <span className="font-bold text-red-600">{sim.result_summary?.predicted_conflicts_count || 0}</span>
                </div>
                <div className="flex justify-between border-b pb-2">
                  <span className="font-semibold text-slate-600">Success Probability</span>
                  <span className="font-bold text-green-600">
                    {sim.result_summary?.success_probability ? `${(sim.result_summary.success_probability * 100).toFixed(0)}%` : 'N/A'}
                  </span>
                </div>
                
                <div className="bg-slate-900 text-slate-300 p-4 rounded-lg font-mono text-xs overflow-x-auto mt-4">
                  <pre>{JSON.stringify(sim.target_state, null, 2)}</pre>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
        {simulations.length === 0 && <p className="text-slate-500 py-8">No simulations run yet.</p>}
      </div>
    </div>
  );
}
