import React, { useEffect, useState } from 'react'
import { api } from '../api.js'
import ScoreCard from './ScoreCard.jsx'
import { LoaderIcon, FileTextIcon, AlertTriangleIcon, BarChartIcon } from './Icons.jsx'

export default function AuditDetail({ auditId, onBack }) {
  const [audit, setAudit] = useState(null)
  const [breakdown, setBreakdown] = useState(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [reportUrl, setReportUrl] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    load()
  }, [auditId])

  async function load() {
    setLoading(true)
    setError('')
    try {
      const a = await api.getAudit(auditId)
      setAudit(a)
      if (a.status === 'completed') {
        const b = await api.getBreakdown(auditId)
        setBreakdown(b)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function generateReport() {
    setGenerating(true)
    setError('')
    try {
      const res = await api.generateReport(auditId)
      setReportUrl(res.url)
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoaderIcon className="w-8 h-8 text-geo-accent animate-spin" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 text-red-700 rounded-xl p-6 text-center">
        <AlertTriangleIcon className="w-6 h-6 mx-auto mb-2" />
        {error}
      </div>
    )
  }

  if (!audit) return null

  return (
    <div className="animate-fade-in-up">
      <button onClick={onBack}
        className="mb-4 text-sm text-gray-500 hover:text-geo-dark transition-colors">
        ← Back to audits
      </button>

      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-geo-dark">{audit.brand_name}</h1>
            <p className="text-gray-500 text-sm mt-1">{audit.industry || 'No industry specified'}</p>
          </div>
          <div className="flex items-center gap-3">
            {audit.status === 'completed' && (
              <button onClick={generateReport} disabled={generating}
                className="inline-flex items-center gap-2 bg-geo-accent hover:bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50">
                {generating ? <LoaderIcon className="w-4 h-4" /> : <FileTextIcon className="w-4 h-4" />}
                {generating ? 'Generating...' : 'PDF Report'}
              </button>
            )}
          </div>
        </div>

        {reportUrl && (
          <div className="mt-4 bg-emerald-50 border border-emerald-200 rounded-lg px-4 py-3 text-sm text-emerald-800">
            Report ready: <a href={reportUrl} target="_blank" rel="noreferrer"
              className="font-semibold underline">Download PDF</a>
          </div>
        )}
      </div>

      {audit.status === 'completed' && breakdown && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            <ScoreCard label="Overall GEO Score" value={breakdown.overall} max={100} color="geo-accent" />
            <ScoreCard label="Visibility" value={breakdown.visibility} />
            <ScoreCard label="Sentiment" value={breakdown.sentiment} />
            <ScoreCard label="Recommendations" value={breakdown.recommendations} />
            <ScoreCard label="Authority" value={breakdown.authority} />
            <ScoreCard label="Keyword Alignment" value={breakdown.keyword_alignment} />
          </div>

          {audit.analysis && (
            <>
              <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
                <h3 className="text-lg font-semibold text-geo-dark mb-4 flex items-center gap-2">
                  <BarChartIcon className="w-5 h-5" /> Insights
                </h3>
                <div className="space-y-3">
                  {audit.analysis.actionable_insights.map((insight, i) => (
                    <div key={i} className="bg-amber-50 border-l-4 border-geo-accent rounded-r-lg px-4 py-3 text-sm text-gray-800">
                      {insight}
                    </div>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
                  <h3 className="text-lg font-semibold text-geo-dark mb-4">Competitor Mentions</h3>
                  <table className="w-full text-sm">
                    <thead><tr className="text-gray-500 text-left"><th className="pb-2">Competitor</th><th className="pb-2 text-right">Mentions</th></tr></thead>
                    <tbody className="divide-y divide-gray-100">
                      {Object.entries(audit.analysis.competitor_mentions).map(([k, v]) => (
                        <tr key={k}><td className="py-2">{k}</td><td className="py-2 text-right font-medium">{v}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
                  <h3 className="text-lg font-semibold text-geo-dark mb-4">Keyword Performance</h3>
                  <table className="w-full text-sm">
                    <thead><tr className="text-gray-500 text-left"><th className="pb-2">Keyword</th><th className="pb-2 text-right">Mentions</th></tr></thead>
                    <tbody className="divide-y divide-gray-100">
                      {Object.entries(audit.analysis.keyword_matches).map(([k, v]) => (
                        <tr key={k}><td className="py-2">{k}</td><td className="py-2 text-right font-medium">{v}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
                <h3 className="text-lg font-semibold text-geo-dark mb-4">Source Breakdown</h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-gray-500 text-left">
                        <th className="pb-2">Source</th>
                        <th className="pb-2 text-right">Brand Mentions</th>
                        <th className="pb-2 text-right">Sentiment</th>
                        <th className="pb-2 text-right">Visibility</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                      {Object.entries(audit.analysis.model_breakdown).map(([src]) => {
                        const bm = audit.analysis.brand_mentions[src] || 0
                        const sent = audit.analysis.sentiment_scores[src] || 0
                        const vis = audit.analysis.visibility_scores[src] || 0
                        return (
                          <tr key={src}>
                            <td className="py-2 font-medium capitalize">{src}</td>
                            <td className="py-2 text-right">{bm}</td>
                            <td className="py-2 text-right">{sent.toFixed(2)}</td>
                            <td className="py-2 text-right">{(vis * 100).toFixed(0)}%</td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </>
      )}

      {audit.status === 'running' && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl p-8 text-center text-blue-700">
          <LoaderIcon className="w-8 h-8 mx-auto mb-3 animate-spin" />
          <p className="font-medium">Audit is running...</p>
          <p className="text-sm mt-1 opacity-70">This may take a few minutes as we query multiple AI models.</p>
        </div>
      )}

      {audit.status === 'pending' && (
        <div className="bg-gray-50 border border-gray-200 rounded-xl p-8 text-center text-gray-500">
          <AlertTriangleIcon className="w-8 h-8 mx-auto mb-3" />
          <p className="font-medium">Audit not started</p>
          <p className="text-sm mt-1">Click the play button in the audit list to begin.</p>
        </div>
      )}
    </div>
  )
}
