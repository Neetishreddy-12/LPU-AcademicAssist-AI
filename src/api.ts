import type { Analytics, AskResponse, DocumentRecord, Health, Settings, SyllabusData } from './types'

export const API_URL: string = (import.meta.env.VITE_API_URL as string | undefined) ?? 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${API_URL}${path}`, init)
  } catch {
    throw new Error(`Cannot reach the backend at ${API_URL}. Start it with: uvicorn main:app --reload --port 8000`)
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const body = await res.json()
      if (typeof body.detail === 'string') message = body.detail
      else if (Array.isArray(body.detail)) message = body.detail.map((d: { msg: string }) => d.msg).join('; ')
    } catch {
      /* keep default message */
    }
    throw new Error(message)
  }
  return res.json() as Promise<T>
}

const json = (body: unknown): RequestInit => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  health: () => request<Health>('/health'),
  ask: (question: string, top_k = 5) => request<AskResponse>('/ask', json({ question, top_k })),
  documents: () => request<{ documents: DocumentRecord[]; settings: Settings }>('/documents'),
  upload: (files: File[]) => {
    const form = new FormData()
    files.forEach((f) => form.append('files', f))
    return request<{ results: (Partial<DocumentRecord> & { name: string; status: string; error?: string })[] }>('/upload', {
      method: 'POST',
      body: form,
    })
  },
  remove: (id: string) => request<{ deleted: string }>(`/documents/${id}`, { method: 'DELETE' }),
  reindex: (chunk_size?: number, chunk_overlap?: number) =>
    request<{ documents: number; chunks: number; seconds: number; settings: Settings }>(
      '/reindex',
      json({ chunk_size, chunk_overlap }),
    ),
  analytics: () => request<Analytics>('/analytics'),
  syllabus: () => request<SyllabusData>('/syllabus'),
}
