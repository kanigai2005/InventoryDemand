import type { Metadata } from 'next';
import './globals.css';
import { AuthProvider } from '@/context/AuthContext';

export const metadata: Metadata = {
  title: 'AI Inventory Pro — India Edition',
  description: 'Climate-Adaptive AI Inventory Management System for Indian Retail. Powered by ML Tournament, dynamic pricing, and bundle optimization.',
  keywords: 'inventory management, AI, machine learning, India, retail, climate-adaptive',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
