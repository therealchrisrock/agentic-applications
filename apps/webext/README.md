# AI Resume Generator Extension

A Chrome extension built with WXT and React that helps users analyze job postings and generate personalized resumes. The extension uses a sidepanel interface for enhanced user experience and seamless communication with background services.

## Features

- **Sidepanel Interface**: Modern sidepanel UI that provides more space and better UX compared to traditional popups
- **Job Analysis**: Analyze job postings to extract key requirements and skills
- **Quick Apply**: Streamlined application process with pre-filled resume data
- **Real-time Communication**: Uses webext-bridge for seamless messaging between sidepanel and background scripts
- **Status Updates**: Live status feedback during operations

## Architecture

- **Sidepanel**: React-based UI (`entrypoints/sidepanel/`) with Tailwind CSS styling
- **Background Script**: Handles message processing and external API communication
- **Content Scripts**: Analyzes job posting content on supported websites
- **Webext-Bridge**: Custom messaging library with sidepanel support for inter-script communication

## Development Setup

### Prerequisites

- Node.js (v18 or later)
- pnpm (for workspace management)
- Chrome browser for testing

### Installation

1. Navigate to the webext directory:
   ```bash
   cd apps/webext
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Start development server:
   ```bash
   pnpm dev
   ```

4. Load the extension in Chrome:
   - Open Chrome and go to `chrome://extensions/`
   - Enable "Developer mode" in the top right
   - Click "Load unpacked" and select the `.output/chrome-mv3-dev` directory
   - The extension will appear in your extensions list

### Development Commands

- `pnpm dev` - Start development server with hot reload
- `pnpm build` - Build production version
- `pnpm compile` - TypeScript type checking
- `pnpm zip` - Create distributable zip file

### Using the Extension

1. **Open Sidepanel**: After loading the extension, click the extension icon in Chrome to open the sidepanel
2. **Analyze Job**: Navigate to a job posting and click "Analyze Job Posting" to extract requirements
3. **Quick Apply**: Use "Quick Apply" to generate and submit application materials
4. **Status Monitoring**: Watch the status area for real-time updates during operations

## Project Structure

```bash
apps/webext/
├── entrypoints/
│   ├── background.ts          # Background script with message handlers
│   ├── content.ts            # Content script for page interaction
│   └── sidepanel/            # Sidepanel React app
│       ├── App.tsx           # Main sidepanel component
│       ├── main.tsx          # React entry point
│       └── index.html        # Sidepanel HTML template
├── public/                   # Static assets and icons
├── wxt.config.ts            # WXT configuration
└── package.json             # Dependencies and scripts
```

## Messaging System

The extension uses a custom webext-bridge library with sidepanel support:

### Sidepanel → Background
```typescript
// Send message from sidepanel
const response = await sendMessage("analyze-job", { url: "..." }, "background");

// Listen for responses in sidepanel
onMessage("status-update", (message) => {
  const data = message.data as { status: string };
  updateUI(data.status);
});
```

### Background → Sidepanel
```typescript
// Handle messages in background
onMessage("analyze-job", async (message) => {
  // Process job analysis
  sendMessage("status-update", { status: "Complete" }, "sidepanel");
  return { result: "Analysis complete" };
});
```

## Building for Production

1. Build the extension:
   ```bash
   pnpm build
   ```

2. Create distribution package:
   ```bash
   pnpm zip
   ```

The built extension will be in `.output/chrome-mv3/` and the zip file in `.output/`.

## Browser Support

- Chrome (Manifest V3)
- Firefox support available via `pnpm dev:firefox` and `pnpm build:firefox`

## Technologies

- **WXT**: Modern web extension framework
- **React 19**: UI library with latest features
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Webext-Bridge**: Cross-context messaging (custom fork with sidepanel support)
- **Vite**: Fast build tooling
