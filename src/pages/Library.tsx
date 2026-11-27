import { useCallback, useEffect, useRef, useState } from 'react'
import { CheckCircle2, FileText, Loader2, RefreshCw, Settings2, Trash2, UploadCloud, XCircle } from 'lucide-react'
import { api } from '../api'
import type { DocumentRecord, Settings } from '../types'
import PageHeader from '../components/PageHeader'
import Notice from '../components/Notice'

const fmtSize = (b: number) => (b > 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`)
const fmtDate = (iso: string) => new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })

export default function Library() {
  const [docs, setDocs] = useState<DocumentRecord[]>([])
  const [settings, setSettings] = useState<Settings>({ chunk_size: 180, chunk_overlap: 40 })
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  const [messages, setMessages] = useState<{ ok: boolean; text: string }[]>([])
  const [drag, setDrag] = useState(false)
  const input = useRef<HTMLInputElement>(null)

  const load = useCallback(() => {
    api.documents().then((r) => { setDocs(r.documents); setSettings(r.settings); setError(null) }).catch((e: Error) => setError(e.message))
  }, [])
  useEffect(load, [load])

  const upload = async (files: FileList | File[]) => {
    const list = Array.from(files)
    if (!list.length) return
    setBusy('upload')
    setMessages([])
    try {
      const res = await api.upload(list)
      setMessages(res.results.map((r) => (r.status === 'indexed'
        ? { ok: true, text: `${r.name} indexed (${r.pages} pages, ${r.chunks} passages)` }
        : { ok: false, text: `${r.name}: ${r.error ?? 'upload failed'}` })))
    } catch (e) {
      setMessages([{ ok: false, text: e instanceof Error ? e.message : 'Upload failed' }])
    } finally {
      setBusy(null)
      load()
    }
  }

  const remove = async (d: DocumentRecord) => {
    if (!window.confirm(`Delete “${d.name}”? Its passages will be removed from search.`)) return
    setBusy(d.id)
    try { await api.remove(d.id) } catch (e) { setError(e instanceof Error ? e.message : 'Delete failed') }
    setBusy(null)
    load()
  }

  const reindex = async () => {
    setBusy('reindex')
    setMessages([])
    try {
      const r = await api.reindex(settings.chunk_size, settings.chunk_overlap)
      setMessages([{ ok: true, text: `Re-indexed ${r.documents} documents into ${r.chunks} passages in ${r.seconds}s` }])
    } catch (e) {
      setMessages([{ ok: false, text: e instanceof Error ? e.message : 'Re-index failed' }])
    }
    setBusy(null)
    load()
  }

  return (
    <div className="page">
      <PageHeader title="Document Library" subtitle="Upload PDFs to make them searchable. Text is extracted, split into passages and indexed." />
      {error && <Notice message={error} onRetry={load} />}

      <div
        className={`dropzone ${drag ? 'dropzone-over' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); void upload(e.dataTransfer.files) }}
        onClick={() => input.current?.click()}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') input.current?.click() }}
      >
        <input ref={input} type="file" accept="application/pdf,.pdf" multiple hidden onChange={(e) => { if (e.target.files) void upload(e.target.files); e.target.value = '' }} />
        {busy === 'upload' ? <Loader2 className="spin" size={30} /> : <UploadCloud size={30} />}
        <strong>{busy === 'upload' ? 'Extracting and indexing…' : 'Drop PDFs here or click to browse'}</strong>
        <span className="muted">Text-based PDFs up to 25 MB. Scanned images are not supported.</span>
      </div>

      {messages.length > 0 && (
        <ul className="upload-msgs" aria-live="polite">
          {messages.map((m, i) => (
            <li key={i} className={m.ok ? 'ok' : 'bad'}>{m.ok ? <CheckCircle2 size={16} /> : <XCircle size={16} />} {m.text}</li>
          ))}
        </ul>
      )}

      <section className="card">
        <div className="card-head">
          <h2 className="card-title"><Settings2 size={18} /> Indexing settings</h2>
          <button className="btn btn-primary" onClick={() => void reindex()} disabled={busy !== null || docs.length === 0}>
            <RefreshCw size={16} className={busy === 'reindex' ? 'spin' : ''} /> Re-index all documents
          </button>
        </div>
        <div className="settings">
          <label>Chunk size (words)
            <input type="number" min={20} max={2000} value={settings.chunk_size} onChange={(e) => setSettings({ ...settings, chunk_size: Number(e.target.value) })} />
          </label>
          <label>Chunk overlap (words)
            <input type="number" min={0} max={1000} value={settings.chunk_overlap} onChange={(e) => setSettings({ ...settings, chunk_overlap: Number(e.target.value) })} />
          </label>
          <p className="muted small">Smaller chunks give more precise citations. Larger chunks keep more context. Re-index after changing either value.</p>
        </div>
      </section>

      <section className="card">
        <h2 className="card-title">Documents ({docs.length})</h2>
        {docs.length === 0 ? (
          <div className="empty-inline"><p className="muted">No documents yet. Upload a PDF to get started.</p></div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Document</th><th>Category</th><th>Pages</th><th>Passages</th><th>Size</th><th>Added</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr>
              </thead>
              <tbody>
                {docs.map((d) => (
                  <tr key={d.id}>
                    <td>
                      <div className="doc-name"><FileText size={16} /> <strong>{d.name}</strong>{d.sample && <span className="chip chip-amber">Demo</span>}</div>
                      {d.error && <div className="error-text small">{d.error}</div>}
                    </td>
                    <td>{d.category}</td>
                    <td>{d.pages}</td>
                    <td>{d.chunks}</td>
                    <td>{fmtSize(d.size_bytes)}</td>
                    <td>{fmtDate(d.uploaded_at)}</td>
                    <td><span className={`badge ${d.status === 'indexed' ? 'badge-teal' : 'badge-amber'}`}>{d.status === 'indexed' ? 'Indexed' : d.status === 'error' ? 'Error' : 'Processing'}</span></td>
                    <td>
                      <button className="icon-btn danger" onClick={() => void remove(d)} disabled={busy !== null} aria-label={`Delete ${d.name}`}>
                        {busy === d.id ? <Loader2 className="spin" size={17} /> : <Trash2 size={17} />}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
