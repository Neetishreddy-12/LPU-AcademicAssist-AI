import { useCallback, useEffect, useMemo, useState } from 'react'
import { BookMarked, Clock, Search, Sparkles } from 'lucide-react'
import { api } from '../api'
import type { Course, PageId, SyllabusData } from '../types'
import PageHeader from '../components/PageHeader'
import Notice from '../components/Notice'
import DemoBanner from '../components/DemoBanner'

export default function Syllabus({ onNavigate }: { onNavigate: (page: PageId, question?: string) => void }) {
  const [data, setData] = useState<SyllabusData | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [openUnits, setOpenUnits] = useState<Set<number>>(new Set([0]))

  const load = useCallback(() => {
    setError(null)
    api.syllabus().then((d) => { setData(d); setSelected(d.courses[0]?.code ?? null) }).catch((e: Error) => setError(e.message))
  }, [])
  useEffect(load, [load])

  const courses = useMemo(() => {
    const needle = query.trim().toLowerCase()
    if (!data) return []
    if (!needle) return data.courses
    return data.courses.filter((c) =>
      [c.code, c.name, c.description, ...c.units.flatMap((u) => [u.title, ...u.topics])].some((t) => t.toLowerCase().includes(needle)),
    )
  }, [data, query])

  const course: Course | undefined = courses.find((c) => c.code === selected) ?? courses[0]

  const toggle = (i: number) =>
    setOpenUnits((prev) => {
      const next = new Set(prev)
      if (next.has(i)) next.delete(i)
      else next.add(i)
      return next
    })

  return (
    <div className="page">
      <PageHeader title="Syllabus Explorer" subtitle={data?.program ?? 'Search courses and browse units and topics.'} />
      <DemoBanner compact />
      {error && <Notice message={error} onRetry={load} />}

      <label className="search">
        <Search size={18} />
        <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search by course, code or topic, for example “transformers”" aria-label="Search courses" />
      </label>

      {data && courses.length === 0 && (
        <div className="card empty"><h3>No course matches “{query}”</h3><p>Try a course code like CSE301 or a topic such as clustering.</p></div>
      )}

      {course && (
        <div className="split">
          <div className="course-list" role="listbox" aria-label="Courses">
            {courses.map((c) => (
              <button
                key={c.code}
                role="option"
                aria-selected={c.code === course.code}
                className={`course-item ${c.code === course.code ? 'course-item-active' : ''}`}
                onClick={() => { setSelected(c.code); setOpenUnits(new Set([0])) }}
              >
                <strong>{c.name}</strong>
                <span>{c.code}, semester {c.semester}</span>
                <span className="chip">{c.credits} credits</span>
              </button>
            ))}
          </div>

          <article className="card course-detail">
            <div className="course-head">
              <div>
                <h2>{course.name}</h2>
                <p className="muted">{course.description}</p>
              </div>
              <button className="btn btn-ghost" onClick={() => onNavigate('assistant', `What topics are covered in ${course.name}?`)}>
                <Sparkles size={16} /> Ask AI about this course
              </button>
            </div>
            <div className="facts">
              <div><span>Code</span><strong>{course.code}</strong></div>
              <div><span>Semester</span><strong>{course.semester}</strong></div>
              <div><span>Credits</span><strong>{course.credits}</strong></div>
              <div><span>L-T-P</span><strong>{course.ltp}</strong></div>
              <div><span>Total hours</span><strong>{course.units.reduce((s, u) => s + u.hours, 0)}</strong></div>
            </div>

            <h3 className="section-title">Units</h3>
            <div className="units">
              {course.units.map((u, i) => (
                <div key={u.title} className={`unit ${openUnits.has(i) ? 'unit-open' : ''}`}>
                  <button className="unit-head" onClick={() => toggle(i)} aria-expanded={openUnits.has(i)}>
                    <span className="unit-num">{i + 1}</span>
                    <strong>{u.title}</strong>
                    <span className="muted small"><Clock size={13} /> {u.hours} h</span>
                  </button>
                  {openUnits.has(i) && (
                    <ul className="topics">
                      {u.topics.map((t) => <li key={t}>{t}</li>)}
                    </ul>
                  )}
                </div>
              ))}
            </div>

            <h3 className="section-title">Assessment</h3>
            <p>{course.assessment}</p>
            <h3 className="section-title"><BookMarked size={17} /> Textbooks</h3>
            <ul className="plain">{course.textbooks.map((t) => <li key={t}>{t}</li>)}</ul>
          </article>
        </div>
      )}
    </div>
  )
}
