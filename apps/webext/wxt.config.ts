import { defineConfig } from 'wxt';

// See https://wxt.dev/api/config.html
export default defineConfig({
  modules: ['@wxt-dev/module-react', "@wxt-dev/auto-icons"],
  dev: {
    server: {
      port: 3002,
    },
  },
  webExt: {
    startUrls: ["https://www.indeed.com/"],
  },
  autoIcons: {
    developmentIndicator: false
  },
  manifest: {
    permissions: ['sidePanel', 'storage', 'tabs'],
    host_permissions: [
      'http://localhost:3001/*', 
      'http://localhost:8000/*',
      'https://www.indeed.com/*',
      'https://indeed.com/*'
    ],
    action: {
      default_title: "Open Agent CV",
      default_icon: {
        16: "icons/16.png",
        32: "icons/32.png",
        48: "icons/48.png",
        128: "icons/128.png"
      }
    },
    side_panel: {
      default_path: "sidepanel.html"
    }
  },
});
