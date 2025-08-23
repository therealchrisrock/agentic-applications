/**
 * Run `build` or `dev` with `SKIP_ENV_VALIDATION` to skip env validation. This is especially useful
 * for Docker builds.
 */
import "./src/env.js";

/** @type {import("next").NextConfig} */
const config = {
  transpilePackages: ["@agentic-applications/ui"],
  
  async rewrites() {
    return [
      // Handle app subdomain routing in production
      {
        source: '/app/:path*',
        destination: '/app/:path*',
      },
      {
        source: '/marketing/:path*', 
        destination: '/marketing/:path*',
      }
    ];
  },

  async redirects() {
    return [
      // Redirect /app root to /dashboard in production when accessing app subdomain directly
      {
        source: '/app',
        destination: '/dashboard',
        permanent: false,
      },
    ];
  },
};

export default config;
