import { redirect } from 'next/navigation';

export default function AppRoot() {
  // This will be handled by middleware, but adding as fallback
  redirect('/dashboard');
}