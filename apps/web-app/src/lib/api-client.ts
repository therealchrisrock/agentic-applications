import { auth } from "~/server/auth";
import { env } from "~/env";

interface ApiClientOptions {
  method?: string;
  body?: object;
  headers?: Record<string, string>;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = env.BACKEND_URL) {
    this.baseUrl = baseUrl;
  }

  async request<T>(
    endpoint: string,
    options: ApiClientOptions = {}
  ): Promise<T> {
    const { method = "GET", body, headers = {} } = options;

    // Get session and API token
    const session = await auth();
    if (!session?.apiToken) {
      throw new Error("No authentication token available");
    }

    const config: RequestInit = {
      method,
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${session.apiToken}`,
        ...headers,
      },
    };

    if (body) {
      config.body = JSON.stringify(body);
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, config);

    if (!response.ok) {
      const error = await response.text();
      throw new Error(`API Error ${response.status}: ${error}`);
    }

    const contentType = response.headers.get("content-type");
    if (contentType && contentType.includes("application/json")) {
      return response.json();
    }

    return response.text() as T;
  }

  async get<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint);
  }

  async post<T>(endpoint: string, data: object): Promise<T> {
    return this.request<T>(endpoint, { method: "POST", body: data });
  }

  async put<T>(endpoint: string, data: object): Promise<T> {
    return this.request<T>(endpoint, { method: "PUT", body: data });
  }

  async delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: "DELETE" });
  }
}

// Export singleton instance
export const apiClient = new ApiClient();