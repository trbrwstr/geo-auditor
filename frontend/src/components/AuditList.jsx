import React from 'react'
import { PlayIcon, FileTextIcon, TrashIcon, CheckCircleIcon, LoaderIcon, AlertTriangleIcon } from './Icons.jsx'

const statusIcons = {
  pending: <AlertTriangleIcon className="w-4 h-4 text-amber-500" />,
  running: <LoaderIcon className="w-4 h-4 text-blue-500" />,
  completed: <CheckCircleIcon className="w-4 h-4 text-emerald-500" />,
}

const statusClass = {
  pending: 'bg-amber-50 text-amber-700',
  running: 'bg-blue-50 text-blue-700',
  completed: 'bg-emerald-50 text-emerald-700',
}

export default function AuditList({ audits, onRun, onDelete, onSelect }) {
  if (!audits.length) {
    return (
      <div className="bg-white rounded-xl border border-gray-100 p-10 text-center text-gray-500">
        No audits yet. Create one above to get started.
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-gray-50 text-gray-600 text-left">
            <th className="px-5 py-3 font-medium">Brand</th>
            <th className="px-5 py-3 font-medium">Industry</th>
            <th className="px-5 py-3 font-medium">Status</th>
            <th className="px-5 py-3 font-medium">Score</th>
            <th className="px-5 py-3 font-medium text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {audits.map(a => (
            <tr key={a.id} className="hover:bg-gray-50/60 transition-colors">
              <td className="px-5 py-3 font-medium text-gray-900">{a.brand_name}</td>
              <td className="px-5 py-3 text-gray-500">{a.industry || '—'}</td>
              <td className="px-5 py-3">
                <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${statusClass[a.status] || 'bg-gray-100 text-gray-600'}`}>
                  {statusIcons[a.status] || null}
                  {a.status}
                </span>
              </td>
              <td className="px-5 py-3">
                {a.overall_score !== null ? (
                  <span className="font-bold text-geo-accent">{a.overall_score.toFixed(1)}</span>
                ) : '—'}
              </td>
              <td className="px-5 py-3 text-right">
                <div className="inline-flex items-center gap-1">
                  {a.status === 'pending' && (
                    <button onClick={() => onRun(a.id)} title="Run Audit"
                      className="p-1.5 rounded-lg hover:bg-gray-100 text-gray-600 transition-colors">
                      <PlayIcon className="w-4 h-4" />
                    </button>
                  )}
                  {a.status === 'completed' && (
                    <button onClick={() => onSelect(a.id)} title="View Report"
                      className="p-1.5 rounded-lg hover:bg-gray-100 text-gray-600 transition-colors">
                      <FileTextIcon className="w-4 h-4" />
                    </button>
                  )}
                  <button onClick={() => onDelete(a.id)} title="Delete"
                    className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
