'use client';
import { useCreateRemediation, useRemediations } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';

export default function RemediationPage() {
  const { data, isLoading } = useRemediations();
  const remediations = data?.items || [];
  const createRemediation = useCreateRemediation();

  const handleGenerate = () => {
    createRemediation.mutate({
      violation_id: 'sample-violation-id', // Example hardcoded for demo
      auto_apply: false
    });
  };

  if (isLoading) return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold tracking-tight">Remediation Planner</h1>
        <Button onClick={handleGenerate} disabled={createRemediation.isPending}>
          {createRemediation.isPending ? 'Generating Plan...' : 'Generate New Remediation Plan'}
        </Button>
      </div>

      <div className="space-y-6">
        {remediations.map((r: any) => (
          <Card key={r.id} className="shadow-lg">
            <CardHeader>
              <CardTitle className="text-xl">Plan: {r.violation?.description || 'System Remediation'}</CardTitle>
              <p className="text-sm text-slate-500">Status: {r.status}</p>
            </CardHeader>
            <CardContent>
              <div className="bg-slate-900 text-slate-300 p-4 rounded-lg font-mono text-sm overflow-x-auto">
                <pre>{JSON.stringify(r.plan_details, null, 2)}</pre>
              </div>
              {r.status === 'pending' && (
                <div className="mt-4 flex gap-4">
                  <Button variant="default">Execute Plan</Button>
                  <Button variant="destructive">Discard</Button>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
        {remediations.length === 0 && <p className="text-slate-500 py-8">No active remediation plans.</p>}
      </div>
    </div>
  );
}
