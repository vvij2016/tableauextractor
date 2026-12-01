import { create } from 'zustand'
import type { WorkbookMetadata } from '../types/metadata'

interface MetadataState {
  fileId: string | null
  filename: string | null
  metadata: WorkbookMetadata | null
  loading: boolean
  error: string | null
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  setMetadata: (fileId: string, filename: string, metadata: WorkbookMetadata) => void
  reset: () => void
}

export const useMetadataStore = create<MetadataState>((set) => ({
  fileId: null,
  filename: null,
  metadata: null,
  loading: false,
  error: null,
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error, loading: false }),
  setMetadata: (fileId, filename, metadata) =>
    set({ fileId, filename, metadata, loading: false, error: null }),
  reset: () => set({ fileId: null, filename: null, metadata: null, loading: false, error: null }),
}))
