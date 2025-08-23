import { createEndpointRuntime } from './internal/endpoint-runtime'
import { createStreamWirings } from './internal/stream'
import { createPersistentPort } from './internal/persistent-port'
import browser from 'webextension-polyfill'

// Chrome API types for sidepanel
declare global {
  interface Chrome {
    sidePanel?: {
      setPanelBehavior: (options: { openPanelOnActionClick: boolean }) => void
      setOptions: (options: { path?: string }) => void
      onShown: {
        addListener: (callback: () => void) => void
        removeListener: (callback: () => void) => void
        hasListener: (callback: () => void) => boolean
      }
      onHidden: {
        addListener: (callback: () => void) => void
        removeListener: (callback: () => void) => void
        hasListener: (callback: () => void) => boolean
      }
      getOptions: (options: { tabId?: number }) => Promise<{ path?: string }>
    }
  }
  var chrome: Chrome | undefined
}

const port = createPersistentPort('sidepanel')
const endpointRuntime = createEndpointRuntime(
  'sidepanel',
  message => port.postMessage(message),
)

port.onMessage(endpointRuntime.handleMessage)

export function setupSidepanel(options: { defaultPath?: string } = {}) {
  if (typeof chrome !== 'undefined' && chrome.sidePanel) {
    chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true })

    if (options.defaultPath) {
      chrome.sidePanel.setOptions({ path: options.defaultPath })
    }
  }
}

export function onSidepanelShown(callback: () => void): () => void {
  if (typeof chrome !== 'undefined' && chrome.sidePanel && chrome.sidePanel.onShown) {
    chrome.sidePanel.onShown.addListener(callback)
    return () => chrome.sidePanel!.onShown.removeListener(callback)
  }
  return () => {}
}

export function onSidepanelHidden(callback: () => void): () => void {
  if (typeof chrome !== 'undefined' && chrome.sidePanel && chrome.sidePanel.onHidden) {
    chrome.sidePanel.onHidden.addListener(callback)
    return () => chrome.sidePanel!.onHidden.removeListener(callback)
  }
  return () => {}
}

export function isSidepanelSupported(): boolean {
  return typeof chrome !== 'undefined' && !!chrome.sidePanel
}

export const { sendMessage, onMessage } = endpointRuntime
export const { openStream, onOpenStreamChannel } = createStreamWirings(endpointRuntime)