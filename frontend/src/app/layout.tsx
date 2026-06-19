import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Dell Compatibility & Configuration Compliance Engine',
  description: 'AI-powered enterprise compatibility intelligence platform for automated compliance validation, root cause analysis, and remediation.',
  keywords: ['Dell', 'Compatibility', 'Compliance', 'BIOS', 'Firmware', 'Enterprise', 'AI'],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body>{children}</body>
    </html>
  );
}
