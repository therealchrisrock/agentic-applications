import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const url = request.nextUrl;
  const hostname = request.headers.get('host') || '';

  // Skip middleware for API routes, static files, and Next.js internals
  if (
    url.pathname.startsWith('/api/') ||
    url.pathname.startsWith('/_next/') ||
    url.pathname.startsWith('/favicon.ico') ||
    url.pathname.startsWith('/static/') ||
    url.pathname.includes('.')
  ) {
    return NextResponse.next();
  }

  // Determine if this is the app subdomain
  const isAppSubdomain = hostname.startsWith('app.') || 
                         hostname.startsWith('app-') || // For preview deployments
                         hostname.includes('-app.'); // For branch deployments

  // For localhost development, check for port-based routing or subdomain
  const isLocalhost = hostname.includes('localhost') || hostname.includes('127.0.0.1');
  const isDevAppSubdomain = isLocalhost && (
    hostname.startsWith('app.localhost') ||
    hostname.includes(':3001') || // Alternative: use different port for app
    url.searchParams.get('app') === 'true' // URL param fallback for dev
  );

  // Combine production and development subdomain detection
  const isApp = isAppSubdomain || isDevAppSubdomain;

  if (isApp) {
    // This is the app subdomain - rewrite to /app routes
    if (url.pathname === '/') {
      // Redirect root to dashboard for app subdomain
      return NextResponse.redirect(new URL('/dashboard', request.url));
    }
    
    // Rewrite app routes to the (app) route group
    if (!url.pathname.startsWith('/app/')) {
      const newUrl = new URL(`/app${url.pathname}`, request.url);
      return NextResponse.rewrite(newUrl);
    }
  } else {
    // This is the marketing site (apex domain)
    // Rewrite to the (marketing) route group
    if (!url.pathname.startsWith('/marketing/')) {
      const newUrl = new URL(`/marketing${url.pathname}`, request.url);
      return NextResponse.rewrite(newUrl);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - public folder files
     */
    '/((?!api|_next/static|_next/image|favicon.ico|.*\\.).*)',
  ],
};