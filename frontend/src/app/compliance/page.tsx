'use client';
import { useViolations, useValidate } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';

export default function CompliancePage() {
  const { data, isLoading } = useViolations();
  const validate = useValidate();
  const violations = data?.items || [];

  const handleRunValidation = () => {
    validate.mutate({ validate_all: true });
  };

  if (isLoading) return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold tracking-tight">Compliance Center</h1>
        <Button onClick={handleRunValidation} disabled={validate.isPending}>
          {validate.isPending ? 'Validating...' : 'Run Global Validation'}
        </Button>
      </div>

      <Card className="shadow-lg border-slate-200 dark:border-slate-800">
        <CardHeader><CardTitle>Active Violations ({violations.length})</CardTitle></CardHeader>
        <CardContent>
          <div className="space-y-4">
            {violations.map((v: any) => (
              <div key={v.id} className="p-4 rounded-xl border border-red-100 bg-red-50 dark:bg-red-950/20 dark:border-red-900 flex justify-between items-center">
                <div>
                  <h3 className="font-bold text-red-800 dark:text-red-400">{v.description}</h3>
                  <p className="text-sm text-red-600 dark:text-red-300 mt-1">
                    {v.component_type} (Expected: {v.expected_version}, Found: {v.current_version})
                  </p>
                </div>
                <div className="flex flex-col items-end">
                  <span className="uppercase text-xs font-bold px-2 py-1 bg-red-200 text-red-900 rounded-full">
                    {v.severity} Risk
                  </span>
                  <span className="text-xs mt-2 text-slate-500">Score: {(v.risk_score * 100).toFixed(0)}%</span>
                </div>
              </div>
            ))}
            {violations.length === 0 && <p className="text-slate-500 text-center py-8">No active violations detected. System is fully compliant.</p>}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
