import type { MetadataRoute } from 'next'
 
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: 'Agent CV - AI-Powered Resume Builder',
    short_name: 'Agent CV',
    description: 'Create professional resumes with AI assistance and job market intelligence',
    start_url: '/',
    display: 'standalone',
    background_color: '#f1f5f9', // --background color
    theme_color: '#fd7f28', // --primary orange color
    icons: [
      {
        src: '/logos/android-chrome-192x192.png',
        sizes: '192x192',
        type: 'image/png',
      },
      {
        src: '/logos/android-chrome-512x512.png',
        sizes: '512x512',
        type: 'image/png',
      },
      {
        src: '/logos/apple-touch-icon.png',
        sizes: '180x180',
        type: 'image/png',
      },
    ],
    categories: ['productivity', 'business', 'utilities']
  }
}