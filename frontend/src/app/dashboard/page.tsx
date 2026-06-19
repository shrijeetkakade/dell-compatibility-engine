'use client';
import { useDashboard } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';

export default function DashboardPage() {
  const { data: dashboard, isLoading } = useDashboard();

  if (isLoading) {
    return <div className="p-8 space-y-4"><Skeleton className="h-32 w-full" /></div>;
  }

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <h1 className="text-4xl font-bold tracking-tight">Enterprise Overview</h1>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white shadow-lg">
          <CardHeader><CardTitle>Total Devices</CardTitle></CardHeader>
          <CardContent><p className="text-4xl font-bold">{dashboard?.total_devices || 0}</p></CardContent>
        </Card>
        <Card className="bg-gradient-to-br from-green-500 to-green-600 text-white shadow-lg">
          <CardHeader><CardTitle>Compliant</CardTitle></CardHeader>
          <CardContent><p className="text-4xl font-bold">{dashboard?.compliant_devices || 0}</p></CardContent>
        </Card>
        <Card className="bg-gradient-to-br from-red-500 to-red-600 text-white shadow-lg">
          <CardHeader><CardTitle>Non-Compliant</CardTitle></CardHeader>
          <CardContent><p className="text-4xl font-bold">{dashboard?.non_compliant_devices || 0}</p></CardContent>
        </Card>
        <Card className="bg-gradient-to-br from-purple-500 to-purple-600 text-white shadow-lg">
          <CardHeader><CardTitle>Active Violations</CardTitle></CardHeader>
          <CardContent><p className="text-4xl font-bold">{dashboard?.active_violations || 0}</p></CardContent>
        </Card>
      </div>
    </div>
  );
}
