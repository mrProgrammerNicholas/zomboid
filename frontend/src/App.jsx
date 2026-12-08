import React, { useEffect, useState } from 'react'

const API_BASE = 'http://localhost:8000/api'

const EMPTY_FORM = {
  id: '',
  name: '',
  item_type: '',
  condition: 'Mint',
  amount: ''
}

export default function App() {
  const [items, setItems] = useState([])
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  const [totalPages, setTotalPages] = useState(1)
  const [totalItems, setTotalItems] = useState(0)

  const [searchQuery, setSearchQuery] = useState('')
  const [idQuery, setIdQuery] = useState('')
  const [filterMode, setFilterMode] = useState('paginated')

  const [statsScope, setStatsScope] = useState('')
  const [statsData, setStatsData] = useState({ scope: 'All Items', total_amount: 0, percentages: {} })

  const [form, setForm] = useState(EMPTY_FORM)
  const [editingRecordId, setEditingRecordId] = useState(null)
  const [error, setError] = useState('')

  const loadPaginated = async (targetPage = page, targetSize = pageSize) => {
    setError('')
    try {
      const res = await fetch(`${API_BASE}/items?page=${targetPage}&page_size=${targetSize}`)
      if (!res.ok) throw new Error('Failed to fetch items')
      const data = await res.json()
      setItems(data.items)
      setPage(data.page)
      setTotalPages(data.total_pages)
      setTotalItems(data.total_items)
      setFilterMode('paginated')
    } catch (err) {
      setError(err.message)
    }
  }

  const loadStats = async (itemName = statsScope) => {
    try {
      const url = itemName.trim()
        ? `${API_BASE}/stats?name=${encodeURIComponent(itemName.trim())}`
        : `${API_BASE}/stats`
      const res = await fetch(url)
      if (!res.ok) throw new Error('Failed to fetch stats')
      const data = await res.json()
      setStatsData(data)
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadPaginated(1, pageSize)
    loadStats('')
  }, [])

  const handleSearchByName = async (e) => {
    e.preventDefault()
    if (!searchQuery.trim()) {
      loadPaginated(1, pageSize)
      return
    }
    setError('')
    try {
      const res = await fetch(`${API_BASE}/items/search?name=${encodeURIComponent(searchQuery.trim())}`)
      if (!res.ok) throw new Error('Search failed')
      const data = await res.json()
      setItems(data)
      setFilterMode('filtered')
    } catch (err) {
      setError(err.message)
    }
  }

  const handleLookupById = async (e) => {
    e.preventDefault()
    if (!idQuery.trim()) {
      loadPaginated(1, pageSize)
      return
    }
    setError('')
    try {
      const res = await fetch(`${API_BASE}/items/${encodeURIComponent(idQuery.trim())}`)
      if (res.status === 404) {
        setItems([])
        setFilterMode('filtered')
        return
      }
      if (!res.ok) throw new Error('Lookup failed')
      const data = await res.json()
      setItems(data)
      setFilterMode('filtered')
    } catch (err) {
      setError(err.message)
    }
  }

  const handleStatsSubmit = (e) => {
    e.preventDefault()
    loadStats(statsScope)
  }

  const handleFormSubmit = async (e) => {
    e.preventDefault()
    setError('')
    const payload = {
      id: Number(form.id),
      name: form.name.trim(),
      item_type: form.item_type.trim(),
      condition: form.condition,
      amount: Number(form.amount)
    }

    try {
      const url = editingRecordId
        ? `${API_BASE}/items/${editingRecordId}`
        : `${API_BASE}/items`
      const method = editingRecordId ? 'PUT' : 'POST'
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      if (!res.ok) throw new Error('Failed to save item')
      setForm(EMPTY_FORM)
      setEditingRecordId(null)
      await loadPaginated(page, pageSize)
      await loadStats(statsScope)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleEdit = (item) => {
    setEditingRecordId(item.record_id)
    setForm({
      id: String(item.id),
      name: item.name,
      item_type: item.item_type,
      condition: item.condition,
      amount: String(item.amount)
    })
  }

  const handleDelete = async (recordId) => {
    setError('')
    try {
      const res = await fetch(`${API_BASE}/items/${recordId}`, { method: 'DELETE' })
      if (!res.ok) throw new Error('Failed to delete item')
      await loadPaginated(page, pageSize)
      await loadStats(statsScope)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="container">
      <header>
        <h1>Zomboid Accounting System</h1>
        <span className="badge">OUTBREAK PROTOCOL Z32-19</span>
      </header>

      {error && <div className="error">{error}</div>}

      <div className="grid">
        <div className="card">
          <h2>Condition Analytics ({statsData.scope})</h2>
          <form className="row" onSubmit={handleStatsSubmit}>
            <input
              type="text"
              placeholder="Exact item name (blank = all)"
              value={statsScope}
              onChange={(e) => setStatsScope(e.target.value)}
            />
            <button type="submit">Calculate</button>
          </form>
          <p style={{ marginBottom: '12px', color: '#94a3b8' }}>
            Total Units: <strong>{statsData.total_amount}</strong>
          </p>
          {Object.keys(statsData.percentages).length === 0 ? (
            <p>No condition data available.</p>
          ) : (
            Object.entries(statsData.percentages).map(([cond, pct]) => (
              <div className="stat-bar-wrap" key={cond}>
                <div className="stat-label">
                  <span>{cond}</span>
                  <span>{pct}%</span>
                </div>
                <div className="stat-track">
                  <div className="stat-fill" style={{ width: `${Math.min(100, pct)}%` }} />
                </div>
              </div>
            ))
          )}
        </div>

        <div className="card">
          <h2>{editingRecordId ? `Edit Record #${editingRecordId}` : 'Add Supply Record'}</h2>
          <form onSubmit={handleFormSubmit}>
            <div className="row">
              <input
                type="number"
                min="1"
                required
                placeholder="Item ID"
                value={form.id}
                onChange={(e) => setForm({ ...form, id: e.target.value })}
              />
              <input
                type="text"
                required
                placeholder="Name"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div className="row">
              <input
                type="text"
                required
                placeholder="Type (Tool, Food...)"
                value={form.item_type}
                onChange={(e) => setForm({ ...form, item_type: e.target.value })}
              />
              <select
                value={form.condition}
                onChange={(e) => setForm({ ...form, condition: e.target.value })}
              >
                <option value="Mint">Mint</option>
                <option value="Good">Good</option>
                <option value="Average">Average</option>
                <option value="Bad">Bad</option>
              </select>
              <input
                type="number"
                min="0"
                required
                placeholder="Amount"
                value={form.amount}
                onChange={(e) => setForm({ ...form, amount: e.target.value })}
              />
            </div>
            <div className="row">
              <button type="submit">{editingRecordId ? 'Update' : 'Create'}</button>
              {editingRecordId && (
                <button
                  type="button"
                  className="secondary"
                  onClick={() => {
                    setEditingRecordId(null)
                    setForm(EMPTY_FORM)
                  }}
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </div>
      </div>

      <div className="card">
        <h2>Supply Inventory</h2>
        <div className="row">
          <form className="row" onSubmit={handleSearchByName}>
            <input
              type="text"
              placeholder="Search by name..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit">Search</button>
          </form>

          <form className="row" onSubmit={handleLookupById}>
            <input
              type="number"
              min="1"
              placeholder="Lookup by ID..."
              value={idQuery}
              onChange={(e) => setIdQuery(e.target.value)}
            />
            <button type="submit">Get ID</button>
          </form>

          {filterMode === 'filtered' && (
            <button
              type="button"
              className="secondary"
              onClick={() => {
                setSearchQuery('')
                setIdQuery('')
                loadPaginated(1, pageSize)
              }}
            >
              Reset Filter
            </button>
          )}
        </div>

        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Type</th>
              <th>Condition</th>
              <th>Amount</th>
              {filterMode === 'paginated' && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {items.length === 0 ? (
              <tr>
                <td colSpan={filterMode === 'paginated' ? 6 : 5}>No records found.</td>
              </tr>
            ) : (
              items.map((item, idx) => (
                <tr key={item.record_id ?? `${item.id}-${idx}`}>
                  <td>{item.id}</td>
                  <td>{item.name}</td>
                  <td>{item.item_type}</td>
                  <td>{item.condition}</td>
                  <td>{item.amount}</td>
                  {filterMode === 'paginated' && (
                    <td className="row" style={{ marginBottom: 0 }}>
                      <button type="button" className="secondary" onClick={() => handleEdit(item)}>
                        Edit
                      </button>
                      <button
                        type="button"
                        className="danger"
                        onClick={() => handleDelete(item.record_id)}
                      >
                        Delete
                      </button>
                    </td>
                  )}
                </tr>
              ))
            )}
          </tbody>
        </table>

        {filterMode === 'paginated' && (
          <div className="pagination">
            <div>
              Page <strong>{page}</strong> of <strong>{totalPages}</strong> (Total: {totalItems})
            </div>
            <div className="row" style={{ marginBottom: 0 }}>
              <select
                value={pageSize}
                onChange={(e) => {
                  const nextSize = Number(e.target.value)
                  setPageSize(nextSize)
                  loadPaginated(1, nextSize)
                }}
              >
                <option value={5}>5 / page</option>
                <option value={10}>10 / page</option>
                <option value={25}>25 / page</option>
                <option value={50}>50 / page</option>
              </select>
              <button
                type="button"
                className="secondary"
                disabled={page <= 1}
                onClick={() => loadPaginated(page - 1, pageSize)}
              >
                Prev
              </button>
              <button
                type="button"
                className="secondary"
                disabled={page >= totalPages}
                onClick={() => loadPaginated(page + 1, pageSize)}
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
