'use client';
import { useDevices } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';

export default function DevicesPage() {
  const { data, isLoading } = useDevices();
  const devices = data?.items || [];

  if (isLoading) {
    return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;
  }

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <h1 className="text-4xl font-bold tracking-tight">Device Inventory</h1>
      <Card className="shadow-lg border-slate-200 dark:border-slate-800">
        <CardHeader><CardTitle>All Endpoints</CardTitle></CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase bg-slate-100 dark:bg-slate-800">
                <tr>
                  <th className="px-6 py-3">Hostname</th>
                  <th className="px-6 py-3">Model</th>
                  <th className="px-6 py-3">OS</th>
                  <th className="px-6 py-3">BIOS</th>
                  <th className="px-6 py-3">Status</th>
                </tr>
              </thead>
              <tbody>
                {devices.map((d: any) => (
                  <tr key={d.id} className="border-b dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-900 transition-colors">
                    <td className="px-6 py-4 font-medium">{d.hostname}</td>
                    <td className="px-6 py-4">{d.model}</td>
                    <td className="px-6 py-4">{d.os_version}</td>
                    <td className="px-6 py-4">{d.bios_version}</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${d.compliance_status === 'compliant' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {d.compliance_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
