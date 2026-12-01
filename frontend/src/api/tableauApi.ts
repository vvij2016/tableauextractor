import axios from 'axios'
import type { UploadResponse, WorkbookMetadata } from '../types/metadata'

const api = axios.create({ baseURL: '/api' })

export async function uploadFile(file: File): Promise<UploadResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<UploadResponse>('/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function fetchMetadata(fileId: string): Promise<WorkbookMetadata> {
  const { data } = await api.get<WorkbookMetadata>(`/metadata/${fileId}`)
  return data
}

export async function downloadExcel(fileId: string, filename: string): Promise<void> {
  const response = await api.get(`/export/excel/${fileId}`, { responseType: 'blob' })
  const url = URL.createObjectURL(new Blob([response.data]))
  const a = document.createElement('a')
  a.href = url
  a.download = `${filename.replace(/\.(twb|twbx)$/i, '')}_metadata.xlsx`
  a.click()
  URL.revokeObjectURL(url)
}

export async function writeToPostgres(
  fileId: string,
  connectionString?: string
): Promise<{ status: string; tables_written: string[]; row_counts: Record<string, number> }> {
  const { data } = await api.post(`/export/postgres/${fileId}`, {
    connection_string: connectionString || null,
  })
  return data
}
