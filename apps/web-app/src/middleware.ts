import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// No special routing needed - all routes are now directly accessible with individual auth layouts
export function middleware(request: NextRequest) {
  return NextResponse.next();
}