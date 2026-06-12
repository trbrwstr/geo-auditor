import React, { useState } from 'react'
import { api } from '../api.js'
import { PlusIcon, LoaderIcon } from './Icons.jsx'

export default function AuditForm({ onCreated }) {
  const [brand, setBrand] = useState('')
  const [website, setWebsite] = useState('')
  const [industry, setIndustry] = useState('')
  const [competitors, setCompetitors] = useState('')
  const [keywords, setKeywords] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const data = {
        brand_name: brand.trim(),
        brand_website: website.trim() || null,
        industry: industry.trim() || null,
        competitors: competitors.split(',').map(s => s.trim()).filter(Boolean),
        keywords: keywords.split(',').map(s => s.trim()).filter(Boolean),
      }
      const audit = await api.createAudit(data)
      setBrand('')
      setWebsite('')
      setIndustry('')
      setCompetitors('')
      setKeywords('')
      onCreated?.(audit)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-8">
      <h2 className="text-lg font-semibold text-geo-dark mb-4">New GEO Audit</h2>
      {error && <div className="bg-red-50 text-red-700 rounded-lg px-4 py-3 mb-4 text-sm">{error}</div>}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Brand Name *</label>
          <input required value={brand} onChange={e => setBrand(e.target.value)}
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-geo-accent focus:border-transparent"
            placeholder="Acme Inc" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Website</label>
          <input value={website} onChange={e => setWebsite(e.target.value)}
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-geo-accent focus:border-transparent"
            placeholder="https://acme.com" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Industry</label>
          <input value={industry} onChange={e => setIndustry(e.target.value)}
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-geo-accent focus:border-transparent"
            placeholder="SaaS, E-commerce, etc." />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Competitors (comma-separated)</label>
          <input value={competitors} onChange={e => setCompetitors(e.target.value)}
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-geo-accent focus:border-transparent"
            placeholder="Competitor A, Competitor B" />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700 mb-1">Keywords (comma-separated)</label>
          <input value={keywords} onChange={e => setKeywords(e.target.value)}
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-geo-accent focus:border-transparent"
            placeholder="cloud computing, AI platform, automation" />
        </div>
      </div>
      <button type="submit" disabled={loading}
        className="mt-5 inline-flex items-center gap-2 bg-geo-dark hover:bg-geo-darker text-white px-5 py-2.5 rounded-lg text-sm font-medium transition-colors disabled:opacity-50">
        {loading ? <LoaderIcon className="w-4 h-4" /> : <PlusIcon className="w-4 h-4" />}
        {loading ? 'Creating...' : 'Create Audit'}
      </button>
    </form>
  )
}
