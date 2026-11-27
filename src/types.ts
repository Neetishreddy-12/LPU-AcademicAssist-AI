export type PageId = 'overview' | 'assistant' | 'syllabus' | 'regulations' | 'library' | 'analytics'

export interface Source {
  rank: number
  chunk_id: string
  document_id: string
  document_name: string
  page: number
  text: string
  semantic_score: number
  bm25_score: number
  hybrid_score: number
  cited: boolean
}

export interface AskResponse {
  question: string
  answer: string
  mode: 'llm' | 'extractive' | 'refusal'
  supported: boolean
  confidence: { score: number; label: string; keyword_coverage: number; top_semantic: number }
  sources: Source[]
  llm_error: string | null
  timing: { retrieval_ms: number; total_ms: number }
}

export interface DocumentRecord {
  id: string
  name: string
  category: string
  sample: boolean
  status: 'indexed' | 'error' | 'processing'
  pages: number
  chunks: number
  size_bytes: number
  uploaded_at: string
  error: string | null
}

export interface Settings {
  chunk_size: number
  chunk_overlap: number
}

export interface Health {
  status: string
  documents: number
  chunks: number
  embedding_backend: string
  llm_provider: string
  answer_mode: 'llm' | 'extractive'
}

export interface Analytics {
  corpus: {
    total_documents: number
    indexed_documents: number
    total_chunks: number
    syllabus_courses: number
    regulations_indexed: number
  }
  usage: {
    questions_asked: number
    questions_answered: number
    questions_refused: number
    refusal_rate: number
    avg_confidence: number
  }
  retrieval: {
    avg_retrieval_ms: number
    avg_total_ms: number
    avg_top_hybrid_score: number
    avg_sources: number
    modes: Record<string, number>
  }
  questions_by_day: { date: string; questions: number }[]
  document_usage: { name: string; count: number }[]
  confidence_distribution: { name: string; value: number }[]
  latency: { n: number; retrieval_ms: number; total_ms: number }[]
  recent: { question: string; ts: string; confidence: number; supported: boolean; mode: string }[]
  system: {
    embedding_backend: string
    llm_provider: string
    chunk_size: number
    chunk_overlap: number
    faiss: boolean
  }
}

export interface Unit {
  title: string
  hours: number
  topics: string[]
}

export interface Course {
  code: string
  name: string
  semester: number
  credits: number
  ltp: string
  description: string
  units: Unit[]
  assessment: string
  textbooks: string[]
}

export interface SyllabusData {
  program: string
  courses: Course[]
}
