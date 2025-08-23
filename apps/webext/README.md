# Agent CV - Browser Extension

The intelligent browser extension for Agent CV's career acceleration platform. Built with WXT, React 19, and modern web extension patterns, providing real-time job analysis, instant CV optimization, and seamless career intelligence directly in your browser.

## 🎯 Core Features

### 🔍 **Smart Job Intelligence**
- **Real-time Job Analysis**: Instantly analyze any job posting to extract key requirements, skills, and fit scores
- **Skill Gap Detection**: Identify missing qualifications and get suggestions for profile enhancement
- **Match Scoring**: AI-powered job-profile compatibility analysis with detailed breakdowns
- **Company Intelligence**: Gather company culture insights, salary ranges, and hiring patterns

### ⚡ **Instant CV Optimization**
- **Job-Specific Tailoring**: Automatically adapt your CV to match specific job requirements
- **ATS Score Optimization**: Real-time feedback on Applicant Tracking System compatibility
- **Keyword Enhancement**: Smart keyword suggestions to improve job posting alignment
- **Template Selection**: AI-recommended CV templates based on industry and role type

### 🚀 **Quick Apply Automation**
- **One-Click Applications**: Streamlined application process with pre-filled, optimized data
- **Form Auto-Fill**: Intelligent form completion using your profile data
- **Application Tracking**: Automatic logging of applications with follow-up reminders
- **Status Monitoring**: Real-time updates on application progress and employer engagement

### 📊 **Career Intelligence Dashboard**
- **Application Analytics**: Track success rates, response times, and application patterns
- **Market Insights**: Salary trends, hiring demand, and skill popularity in your field
- **Professional Growth**: Personalized career path recommendations and skill development suggestions
- **Network Expansion**: Connection opportunities and professional relationship building

### 🌐 **Microsite Integration**
- **Professional Presence**: Quick access to your personal career website and portfolio
- **Visitor Analytics**: Track recruiter engagement and profile views
- **Content Updates**: Sync achievements and experiences across all platforms
- **SEO Optimization**: Enhanced discoverability for passive job opportunities

## 🏗️ Technical Architecture

### Modern Extension Framework
- **WXT Framework**: Modern web extension development with Vite build system and hot reload
- **Manifest V3**: Latest Chrome extension API with enhanced security and performance
- **React 19**: Latest React features including concurrent rendering and automatic batching
- **TypeScript**: Full type safety across all extension contexts

### Extension Components
- **Sidepanel Interface**: React-based UI (`entrypoints/sidepanel/`) with modern Tailwind CSS styling
- **Background Scripts**: Service worker handling API communication, job analysis, and data synchronization
- **Content Scripts**: Page analysis engines for job posting extraction and form interaction
- **Custom Bridge**: Enhanced webext-bridge library with sidepanel support for seamless cross-context messaging

## 🚀 Development Setup

### Prerequisites
- **Node.js 18+** and **pnpm 8+** for package management
- **Chrome/Chromium browser** for development and testing
- **Agent CV backend** running locally (see [backend README](../../backend/README.md))
- **Agent CV web app** for authentication and profile sync

### Quick Start

1. **Navigate to extension directory**:
   ```bash
   cd apps/webext
   ```

2. **Install dependencies**:
   ```bash
   pnpm install
   ```

3. **Start development server**:
   ```bash
   pnpm dev                 # Chrome development (default)
   pnpm dev:chrome          # Chrome with specific port
   pnpm dev:firefox         # Firefox development
   ```

4. **Load extension in browser**:
   
   **For Chrome:**
   - Open `chrome://extensions/`
   - Enable "Developer mode" (top-right toggle)
   - Click "Load unpacked" → select `.output/chrome-mv3-dev/`
   - Extension appears in toolbar and extensions list
   
   **For Firefox:**
   - Open `about:debugging`
   - Click "This Firefox" → "Load Temporary Add-on"
   - Select `manifest.json` from `.output/firefox-mv2-dev/`

### ⚠️ **Important: UI Component Changes**

The browser extension uses shared UI components from `@agentic-applications/ui`. **Unlike the web-app which supports Hot Module Replacement (HMR), the extension requires manual compilation when UI components are modified.**

**When you edit UI components in `packages/ui/src/`:**

1. **Rebuild the UI package**:
   ```bash
   # From repository root
   pnpm build
   
   # OR rebuild just the UI package
   cd packages/ui
   pnpm build
   ```

2. **Restart the extension dev server**:
   ```bash
   cd apps/webext
   pnpm dev
   ```

3. **Reload the extension** in your browser:
   - **Chrome**: Go to `chrome://extensions/` → click reload icon on Agent CV extension
   - **Firefox**: Go to `about:debugging` → click "Reload" on the extension

**Why this is needed:** The extension imports UI components from the compiled `dist/` folder, not the source files. This ensures production builds work correctly but requires manual recompilation during development.

## 🛠️ Development Commands

### Core Development
```bash
pnpm dev                    # Start Chrome development server
pnpm dev:chrome            # Chrome with custom port (3002)
pnpm dev:firefox           # Firefox development server
```

### Building & Distribution
```bash
pnpm build                 # Build for Chrome production
pnpm build:firefox         # Build for Firefox production
pnpm zip                   # Create Chrome distribution zip
pnpm zip:firefox          # Create Firefox distribution zip
```

### Code Quality
```bash
pnpm compile              # TypeScript type checking
pnpm lint                 # ESLint code linting
pnpm lint:fix             # Auto-fix linting issues
pnpm format               # Format code with Prettier
pnpm format:check         # Check code formatting
pnpm type-check           # Full TypeScript validation
```

## 📖 Usage Guide

### Getting Started
1. **Authentication**: Sign in to your Agent CV account through the extension
2. **Profile Sync**: Ensure your profile is complete in the web app for optimal results
3. **Permission Setup**: Grant necessary permissions for page analysis and form filling

### Core Workflows

**Job Analysis:**
1. Navigate to any job posting (LinkedIn, Indeed, company websites)
2. Click the Agent CV extension icon to open the sidepanel
3. Click "Analyze Job Posting" for instant requirement extraction and fit scoring
4. Review skill gaps and enhancement suggestions

**CV Optimization:**
1. From the job analysis results, click "Optimize CV"
2. Review AI-generated improvements and keyword enhancements
3. Download the optimized CV or save to your profile
4. Track ATS compatibility scores and optimization suggestions

**Quick Apply:**
1. Use "Quick Apply" for supported job boards
2. Review pre-filled application data and make any necessary adjustments
3. Submit directly through the extension with automatic tracking
4. Monitor application status and follow-up reminders

**Career Intelligence:**
1. Access your dashboard directly from the extension
2. View application analytics, market insights, and growth recommendations
3. Track professional network expansion and engagement metrics

## 📁 Project Structure

```text
apps/webext/
├── entrypoints/                    # Extension entry points
│   ├── background.ts              # Service worker (Manifest V3)
│   ├── content.ts                 # Content script for page interaction
│   └── sidepanel/                 # Modern sidepanel interface
│       ├── App.tsx                # Main React application
│       ├── main.tsx               # React app entry point
│       ├── index.html             # HTML template
│       ├── components/            # React components
│       │   ├── AuthManager.tsx    # Authentication handling
│       │   ├── Dashboard.tsx      # Career intelligence dashboard
│       │   ├── JobAnalysis.tsx    # Job analysis interface
│       │   ├── QuickApply.tsx     # Application automation
│       │   └── ResumeMatch.tsx    # CV optimization tools
│       ├── hooks/                 # Custom React hooks
│       │   ├── useRouter.ts       # Navigation utilities
│       │   └── useStorage.ts      # Extension storage management
│       └── utils/                 # Utility functions
│           └── api-client.ts      # Backend API communication
├── public/                         # Static assets
│   └── icon/                      # Extension icons (16-128px)
├── assets/                        # Build assets and resources
├── wxt.config.ts                  # WXT framework configuration
├── tailwind.config.js             # Tailwind CSS configuration
├── tsconfig.json                  # TypeScript configuration
└── package.json                   # Dependencies and scripts
```

## 🔄 Communication Architecture

### Inter-Context Messaging
The extension uses an enhanced webext-bridge system with full sidepanel support:

#### Sidepanel ↔ Background Communication
```typescript
// Sidepanel to Background
import { sendMessage, onMessage } from '@agentic-applications/webext-bridge';

// Job analysis request
const analysisResult = await sendMessage(
  'analyze-job', 
  { url: window.location.href, jobContent: extractedText },
  'background'
);

// Real-time status updates
onMessage('analysis-progress', ({ data }) => {
  updateProgressBar(data.percentage);
  setStatusMessage(data.message);
});
```

#### Background Processing
```typescript
// Background script handlers
onMessage('analyze-job', async ({ data, sender }) => {
  // Send progress updates
  sendMessage('analysis-progress', { percentage: 25, message: 'Extracting requirements...' }, 'sidepanel');
  
  // Process with AI backend
  const analysis = await analyzeJobPosting(data);
  
  sendMessage('analysis-progress', { percentage: 100, message: 'Complete!' }, 'sidepanel');
  return { success: true, analysis };
});
```

#### Content Script Integration
```typescript
// Page content extraction
const jobData = extractJobPosting();
const companyData = extractCompanyInfo();

// Send to background for processing
sendMessage('job-extracted', { jobData, companyData }, 'background');
```

## 📦 Production Build & Distribution

### Build Process
```bash
# Production builds
pnpm build                 # Chrome (Manifest V3)
pnpm build:firefox         # Firefox (Manifest V2)

# Distribution packages
pnpm zip                   # Chrome Web Store package
pnpm zip:firefox           # Firefox Add-on package
```

### Build Output
- **Chrome**: `.output/chrome-mv3/` → `.output/[name]-[version]-chrome.zip`
- **Firefox**: `.output/firefox-mv2/` → `.output/[name]-[version]-firefox.zip`

### Store Submission

**Chrome Web Store:**
1. Upload the Chrome zip file to [Chrome Developer Dashboard](https://chrome.google.com/webstore/devconsole/)
2. Complete store listing with screenshots and descriptions
3. Submit for review (typically 1-3 days)

**Firefox Add-ons:**
1. Upload the Firefox zip to [Firefox Developer Hub](https://addons.mozilla.org/developers/)
2. Complete listing with metadata and screenshots
3. Submit for review (typically 1-7 days)

### Version Management
Version updates are managed through `package.json` and automatically applied to both manifest files during build.

## 🌐 Browser Compatibility

| Browser | Manifest | Status | Development | Production |
|---------|----------|--------|-------------|------------|
| **Chrome** | V3 | ✅ Primary | `pnpm dev` | `pnpm build` |
| **Edge** | V3 | ✅ Compatible | `pnpm dev` | `pnpm build` |
| **Firefox** | V2 | ✅ Supported | `pnpm dev:firefox` | `pnpm build:firefox` |
| **Safari** | - | 🚧 Planned | - | - |

### Feature Support
- **Sidepanel**: Chrome 114+, Edge 114+ (Firefox uses popup fallback)
- **Service Workers**: Full Manifest V3 support in Chrome/Edge
- **Content Scripts**: Universal support across all browsers
- **Storage API**: Cross-browser compatibility with unified interface

## 🛠️ Technology Stack

### Core Framework
- **WXT 0.20+**: Modern web extension development with zero-config setup
- **Vite**: Lightning-fast build system with HMR and optimized bundling
- **Manifest V3**: Latest Chrome extension architecture with enhanced security

### Frontend Technologies
- **React 19**: Latest React with concurrent features and automatic batching
- **TypeScript**: Full type safety with strict mode enabled
- **Tailwind CSS 4**: Utility-first styling with CSS-in-JS engine
- **Lucide Icons**: Consistent, customizable icon system

### Extension-Specific Libraries
- **@wxt-dev/storage**: Type-safe extension storage with automatic serialization
- **Webext-Bridge**: Enhanced cross-context messaging with sidepanel support
- **Chrome Types**: Full TypeScript definitions for Chrome extension APIs

### Development Tools
- **ESLint**: Code quality and consistency enforcement
- **Prettier**: Automated code formatting with Tailwind plugin
- **PostCSS**: CSS processing with Tailwind and autoprefixer

## 🤝 Contributing

### Development Workflow
1. **Setup**: Follow the development setup instructions above
2. **Feature Branch**: Create branch from `main` for new features
3. **Development**: Use `pnpm dev` for hot reload development
4. **Testing**: Test across Chrome and Firefox browsers
5. **Code Quality**: Run `pnpm lint && pnpm type-check` before commits
6. **Pull Request**: Submit PR with detailed description and testing notes

### Code Standards
- **TypeScript**: All new code must be fully typed
- **React Patterns**: Use hooks, context, and modern patterns
- **Component Structure**: Follow the established component architecture
- **Messaging**: Use the webext-bridge pattern for all cross-context communication
- **Error Handling**: Implement proper error boundaries and fallbacks

### Commit Convention
```bash
feat(extension): add job analysis automation
fix(sidepanel): resolve authentication state sync
docs(readme): update installation instructions
```

## 📚 Resources

### Documentation
- [WXT Framework Documentation](https://wxt.dev/)
- [Chrome Extension API Reference](https://developer.chrome.com/docs/extensions/)
- [Firefox Extension API](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions)
- [React 19 Documentation](https://react.dev/)

### Project Resources
- [Web Application Documentation](../web-app/README.md)
- [Backend API Documentation](../../backend/README.md)
- [Architecture Overview](../../docs/architecture.md)

### Development Resources
- [Extension Store Guidelines](https://developer.chrome.com/docs/webstore/program-policies/)
- [Manifest V3 Migration Guide](https://developer.chrome.com/docs/extensions/migrating/)
- [WebExtension Polyfill](https://github.com/mozilla/webextension-polyfill)
