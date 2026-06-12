import React from 'react'

export default function ScoreCard({ label, value, max = 25, color = 'geo-accent' }) {
  const pct = Math.min((value / max) * 100, 100)
  const colorClass = color === 'geo-accent' ? 'bg-geo-accent' : 'bg-emerald-500'

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 animate-fade-in-up">
      <div className="text-sm font-medium text-gray-500 mb-2">{label}</div>
      <div className="flex items-end gap-2 mb-3">
        <span className="text-3xl font-bold text-gray-900">{value.toFixed(1)}</span>
        <span className="text-sm text-gray-400 mb-1">/ {max}</span>
      </div>
      <div className="w-full bg-gray-100 rounded-full h-2.5 overflow-hidden">
        <div
          className={`${colorClass} h-2.5 rounded-full transition-all duration-700`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}
