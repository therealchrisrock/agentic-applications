/**
 * @jest-environment jsdom
 */

import { describe, it, expect, beforeEach, jest } from '@jest/globals';

// Mock the auth module
jest.mock('~/server/auth', () => ({
  auth: jest.fn(),
}));

// Mock the env module
jest.mock('~/env', () => ({
  env: {
    BACKEND_URL: 'http://localhost:8000',
  },
}));

// Mock fetch globally
global.fetch = jest.fn();

describe('ApiClient', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should include authorization header when token is available', async () => {
    const mockAuth = require('~/server/auth').auth as jest.MockedFunction<any>;
    const mockFetch = global.fetch as jest.MockedFunction<typeof fetch>;

    // Mock successful auth with API token
    mockAuth.mockResolvedValue({
      apiToken: 'mock-jwt-token-12345',
      user: { id: 'user-123', email: 'test@example.com' },
    });

    // Mock successful API response
    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ data: 'success' }),
      headers: new Headers({ 'content-type': 'application/json' }),
    } as Response);

    // Dynamically import to ensure mocks are in place
    const { apiClient } = await import('~/lib/api-client');

    await apiClient.get('/test-endpoint');

    expect(mockFetch).toHaveBeenCalledWith(
      'http://localhost:8000/test-endpoint',
      {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer mock-jwt-token-12345',
        },
      }
    );
  });

  it('should throw error when no auth token is available', async () => {
    const mockAuth = require('~/server/auth').auth as jest.MockedFunction<any>;

    // Mock auth without API token
    mockAuth.mockResolvedValue({
      user: { id: 'user-123', email: 'test@example.com' },
      // no apiToken
    });

    const { apiClient } = await import('~/lib/api-client');

    await expect(apiClient.get('/test-endpoint')).rejects.toThrow(
      'No authentication token available'
    );
  });

  it('should handle API errors correctly', async () => {
    const mockAuth = require('~/server/auth').auth as jest.MockedFunction<any>;
    const mockFetch = global.fetch as jest.MockedFunction<typeof fetch>;

    mockAuth.mockResolvedValue({
      apiToken: 'mock-jwt-token-12345',
    });

    // Mock API error response
    mockFetch.mockResolvedValue({
      ok: false,
      status: 401,
      text: async () => 'Unauthorized',
    } as Response);

    const { apiClient } = await import('~/lib/api-client');

    await expect(apiClient.get('/test-endpoint')).rejects.toThrow(
      'API Error 401: Unauthorized'
    );
  });

  it('should send POST requests with correct body', async () => {
    const mockAuth = require('~/server/auth').auth as jest.MockedFunction<any>;
    const mockFetch = global.fetch as jest.MockedFunction<typeof fetch>;

    mockAuth.mockResolvedValue({
      apiToken: 'mock-jwt-token-12345',
    });

    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ success: true }),
      headers: new Headers({ 'content-type': 'application/json' }),
    } as Response);

    const { apiClient } = await import('~/lib/api-client');

    const testData = { name: 'Test', value: 123 };
    await apiClient.post('/test-endpoint', testData);

    expect(mockFetch).toHaveBeenCalledWith(
      'http://localhost:8000/test-endpoint',
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer mock-jwt-token-12345',
        },
        body: JSON.stringify(testData),
      }
    );
  });
});