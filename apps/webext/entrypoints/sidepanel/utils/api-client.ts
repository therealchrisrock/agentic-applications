import { browser } from 'wxt/browser';

interface ApiClientOptions {
  method?: string;
  body?: object;
  headers?: Record<string, string>;
}

class ExtensionApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  async getAuthToken(): Promise<string | null> {
    try {
      const result = await browser.storage.local.get(['authToken']);
      return result.authToken || null;
    } catch (error) {
      console.error('Error getting auth token:', error);
      return null;
    }
  }

  async request<T>(
    endpoint: string,
    options: ApiClientOptions = {}
  ): Promise<T> {
    const { method = 'GET', body, headers = {} } = options;

    // Get authentication token from storage
    const token = await this.getAuthToken();
    if (!token) {
      throw new Error('No authentication token available. Please sign in.');
    }

    const config: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...headers,
      },
    };

    if (body) {
      config.body = JSON.stringify(body);
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, config);

    if (!response.ok) {
      if (response.status === 401) {
        // Clear invalid token
        await browser.storage.local.remove(['authToken', 'user']);
        throw new Error('Authentication expired. Please sign in again.');
      }
      
      const error = await response.text();
      throw new Error(`API Error ${response.status}: ${error}`);
    }

    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      return response.json();
    }

    return response.text() as T;
  }

  async get<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint);
  }

  async post<T>(endpoint: string, data: object): Promise<T> {
    return this.request<T>(endpoint, { method: 'POST', body: data });
  }

  async put<T>(endpoint: string, data: object): Promise<T> {
    return this.request<T>(endpoint, { method: 'PUT', body: data });
  }

  async delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'DELETE' });
  }
}

// Export singleton instance
export const extensionApiClient = new ExtensionApiClient();