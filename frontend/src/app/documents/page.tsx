'use client';
import { useDocuments, useUploadDocument } from '@/hooks/useApi';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { useState } from 'react';

export default function DocumentsPage() {
  const { data, isLoading } = useDocuments();
  const documents = data?.items || [];
  const uploadDoc = useUploadDocument();
  const [file, setFile] = useState<File | null>(null);

  const handleUpload = () => {
    if (file) {
      uploadDoc.mutate(file);
      setFile(null);
    }
  };

  if (isLoading) return <div className="p-8 space-y-4"><Skeleton className="h-64 w-full" /></div>;

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold tracking-tight">Knowledge Documents</h1>
        <div className="flex gap-4 items-center">
          <input 
            type="file" 
            accept="application/pdf"
            className="text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />
          <Button onClick={handleUpload} disabled={!file || uploadDoc.isPending}>
            {uploadDoc.isPending ? 'Uploading...' : 'Upload Document'}
          </Button>
        </div>
      </div>

      <Card className="shadow-lg border-slate-200 dark:border-slate-800">
        <CardHeader><CardTitle>Processed Documents</CardTitle></CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase bg-slate-100 dark:bg-slate-800">
                <tr>
                  <th className="px-6 py-3">Filename</th>
                  <th className="px-6 py-3">Size</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3">Uploaded</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((d: any) => (
                  <tr key={d.id} className="border-b dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-900 transition-colors">
                    <td className="px-6 py-4 font-medium">{d.original_filename}</td>
                    <td className="px-6 py-4">{(d.file_size / 1024).toFixed(1)} KB</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                        d.status === 'processed' ? 'bg-green-100 text-green-800' : 
                        d.status === 'failed' ? 'bg-red-100 text-red-800' : 
                        'bg-blue-100 text-blue-800'
                      }`}>
                        {d.status}
                      </span>
                    </td>
                    <td className="px-6 py-4">{new Date(d.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {documents.length === 0 && <p className="text-slate-500 text-center py-8">No documents uploaded.</p>}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
