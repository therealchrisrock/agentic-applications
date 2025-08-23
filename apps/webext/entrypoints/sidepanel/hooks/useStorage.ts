import { useEffect, useState } from 'react';
import { storage } from '@wxt-dev/storage';

/**
 * Generic hook for using browser storage with React
 * @param key - The storage key
 * @param defaultValue - Default value if nothing is stored
 * @param area - Storage area ('local' or 'sync')
 * @returns [value, setValue, isLoading]
 */
export function useStorage<T>(
  key: string, 
  defaultValue: T, 
  area: 'local' | 'sync' = 'local'
) {
  const [value, setValue] = useState<T>(defaultValue);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const loadValue = async () => {
      try {
        const storedValue = await storage.getItem<T>(`${area}:${key}`);
        if (storedValue !== null && storedValue !== undefined) {
          setValue(storedValue);
        }
      } catch (error) {
        console.error('Failed to load stored value:', error);
      } finally {
        setIsLoading(false);
      }
    };

    loadValue();

    // Watch for changes
    const unwatch = storage.watch<T>(`${area}:${key}`, (newValue: T | null) => {
      if (newValue !== null && newValue !== undefined) {
        setValue(newValue);
      }
    });

    return unwatch;
  }, [key, area]);

  const updateValue = async (newValue: T) => {
    try {
      setValue(newValue);
      await storage.setItem(`${area}:${key}`, newValue);
    } catch (error) {
      console.error('Failed to persist value:', error);
      // Revert on error if possible
      try {
        const currentValue = await storage.getItem<T>(`${area}:${key}`);
        if (currentValue !== null && currentValue !== undefined) {
          setValue(currentValue);
        }
      } catch {
        // If we can't revert, keep the new value locally
      }
    }
  };

  return [value, updateValue, isLoading] as const;
}