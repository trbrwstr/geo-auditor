import React, { useState, useEffect } from 'react'
import { Routes, Route } from 'react-router-dom'
import { api } from './api.js'
import AuditForm from './components/AuditForm.jsx'
import AuditList from './components/AuditList.jsx'
import AuditDetail from './components/AuditDetail.jsx'
import { SearchIcon, LoaderIcon } from './components/Icons.jsx'

function Dashboard() {
  const [audits, setAudits] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedId, setSelectedId] = useState(null)
  const [runningId, setRunningId] = useState(null)

  async function fetchAudits() {
    setLoading(true)
    try {
      const data = await api.listAudits()
      setAudits(data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchAudits() }, [])

  async function handleRun(id) {
    setRunningId(id)
    try {
      await api.runAudit(id)
      await fetchAudits()
    } catch (e) {
      alert('Run failed: ' + e.message)
    } finally {
      setRunningId(null)
    }
  }

  async function handleDelete(id) {
    if (!confirm('Delete this audit?')) return
    try {
      await api.deleteAudit(id)
      setAudits(prev => prev.filter(a => a.id !== id))
      if (selectedId === id) setSelectedId(null)
    } catch (e) {
      alert('Delete failed: ' + e.message)
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <header className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="bg-geo-dark text-white p-2 rounded-lg">
            <SearchIcon className="w-6 h-6" />
          </div>
          <h1 className="text-3xl font-bold text-geo-dark">GEO Auditor</h1>
        </div>
        <p className="text-gray-500 text-sm ml-[52px]">
          Generative Engine Optimization — Audit your brand's AI search presence across ChatGPT, Gemini, Claude, Perplexity, and Copilot.
        </p>
      </header>

      {selectedId ? (
        <AuditDetail auditId={selectedId} onBack={() => setSelectedId(null)} />
      ) : (
        <>
          <AuditForm onCreated={fetchAudits} />

          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-geo-dark">Audits</h2>
            {runningId && (
              <span className="inline-flex items-center gap-2 text-sm text-blue-600 bg-blue-50 px-3 py-1 rounded-full">
                <LoaderIcon className="w-4 h-4 animate-spin" />
                Running audit #{runningId}...
              </span>
            )}
          </div>

          {loading ? (
            <div className="flex items-center justify-center h-40">
              <LoaderIcon className="w-8 h-8 text-geo-accent animate-spin" />
            </div>
          ) : (
            <AuditList
              audits={audits}
              onRun={handleRun}
              onDelete={handleDelete}
              onSelect={setSelectedId}
            />
          )}
        </>
      )}
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="*" element={<Dashboard />} />
    </Routes>
  )
}
