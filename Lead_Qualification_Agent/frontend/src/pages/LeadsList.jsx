/**
 * LeadsList.jsx — All leads with filtering, search, and status overview.
 * 
 * Features:
 * - Search by name/email
 * - Filter by classification (HOT/WARM/COLD/All)
 * - Filter by lead source
 * - Click to open lead detail
 */

import { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Users, RefreshCw, ArrowRight } from 'lucide-react';

import { leadsApi } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const CLASSIFICATION_FILTERS = ['All', 'HOT', 'WARM', 'COLD', 'Unqualified'];
const SOURCE_FILTERS = ['All', 'Meta Ads', 'Google Ads', 'Website Form', 'WhatsApp Inquiry', 'Phone Inquiry'];

export default function LeadsList() {
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [classFilter, setClassFilter] = useState('All');
  const [sourceFilter, setSourceFilter] = useState('All');
  const navigate = useNavigate();

  const fetchLeads = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await leadsApi.getAll();
      setLeads(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchLeads(); }, []);

  const filteredLeads = useMemo(() => {
    return leads.filter((lead) => {
      const matchesSearch =
        !searchQuery ||
        lead.full_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        lead.email.toLowerCase().includes(searchQuery.toLowerCase()) ||
        lead.mobile_number.includes(searchQuery);

      const matchesClass =
        classFilter === 'All' ||
        (classFilter === 'Unqualified' && !lead.classification) ||
        lead.classification === classFilter;

      const matchesSource =
        sourceFilter === 'All' || lead.lead_source === sourceFilter;

      return matchesSearch && matchesClass && matchesSource;
    });
  }, [leads, searchQuery, classFilter, sourceFilter]);

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Loading leads...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state">
        <h3>Failed to load leads</h3>
        <p>{error}</p>
        <button className="btn btn-primary mt-4" onClick={fetchLeads}>Retry</button>
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up">
      <div className="page-header">
        <div className="page-header-left">
          <h1>All Leads</h1>
          <p>{leads.length} leads in your pipeline</p>
        </div>
        <button className="btn btn-secondary" onClick={fetchLeads}>
          <RefreshCw size={15} /> Refresh
        </button>
      </div>

      {/* Search + Filters */}
      <div className="card" style={{ marginBottom: 'var(--space-5)', padding: 'var(--space-4) var(--space-5)' }}>
        <div className="filter-bar">
          <div style={{ position: 'relative', flex: '0 0 auto' }}>
            <Search size={15} style={{
              position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)',
              color: 'var(--color-text-muted)'
            }} />
            <input
              className="search-input"
              style={{ paddingLeft: 36 }}
              placeholder="Search by name, email, phone..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {CLASSIFICATION_FILTERS.map((f) => (
              <button
                key={f}
                className={`filter-chip ${classFilter === f ? 'active' : ''}`}
                onClick={() => setClassFilter(f)}
              >
                {f === 'HOT' ? '🔥' : f === 'WARM' ? '🌤️' : f === 'COLD' ? '❄️' : ''} {f}
              </button>
            ))}
          </div>

          <select
            className="form-input"
            style={{ width: 'auto', paddingTop: 6, paddingBottom: 6 }}
            value={sourceFilter}
            onChange={(e) => setSourceFilter(e.target.value)}
          >
            {SOURCE_FILTERS.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Leads Table */}
      <div className="card" style={{ padding: 0 }}>
        {filteredLeads.length === 0 ? (
          <div className="empty-state">
            <Users size={48} />
            <h3>No leads found</h3>
            <p>Try adjusting your search or filters</p>
          </div>
        ) : (
          <div className="table-container" style={{ border: 'none' }}>
            <table className="table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Name</th>
                  <th>Contact</th>
                  <th>Source</th>
                  <th>Classification</th>
                  <th>Score</th>
                  <th>Stages</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {filteredLeads.map((lead) => (
                  <tr key={lead.id} style={{ cursor: 'pointer' }}
                    onClick={() => navigate(`/leads/${lead.id}`)}>
                    <td style={{ color: 'var(--color-text-muted)', fontWeight: 600 }}>#{lead.id}</td>
                    <td>
                      <div style={{ fontWeight: 600 }}>{lead.full_name}</div>
                    </td>
                    <td>
                      <div style={{ fontSize: 12 }}>{lead.email}</div>
                      <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>{lead.mobile_number}</div>
                    </td>
                    <td><span className="source-tag">{lead.lead_source}</span></td>
                    <td><StatusBadge classification={lead.classification} /></td>
                    <td>
                      {lead.total_score !== null
                        ? <span style={{ fontWeight: 800, fontSize: 16, color: 'var(--color-primary)' }}>
                            {lead.total_score}
                          </span>
                        : <span style={{ color: 'var(--color-text-muted)' }}>—</span>}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 5 }}>
                        <StageIndicator done={lead.is_qualified} label="Q" title="Qualified" />
                        <StageIndicator done={lead.is_scored} label="S" title="Scored" />
                        <StageIndicator done={lead.has_conversation} label="AI" title="Counseled" />
                        <StageIndicator done={lead.is_escalated} label="E" title="Escalated" color="orange" />
                        <StageIndicator done={lead.has_followup} label="F" title="Follow-up" />
                      </div>
                    </td>
                    <td>
                      <button
                        className="btn btn-primary btn-sm"
                        onClick={(e) => { e.stopPropagation(); navigate(`/leads/${lead.id}`); }}
                      >
                        View <ArrowRight size={13} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div style={{ marginTop: 'var(--space-3)', fontSize: 12, color: 'var(--color-text-muted)' }}>
        Showing {filteredLeads.length} of {leads.length} leads
      </div>
    </div>
  );
}

function StageIndicator({ done, label, title, color }) {
  return (
    <div title={title} style={{
      width: 24, height: 24,
      borderRadius: '50%',
      background: done
        ? (color === 'orange' ? '#FFF7ED' : 'var(--color-primary-light)')
        : 'var(--color-secondary)',
      border: `1.5px solid ${done
        ? (color === 'orange' ? '#FED7AA' : 'var(--color-primary)')
        : 'var(--color-border)'}`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontSize: 9,
      fontWeight: 700,
      color: done
        ? (color === 'orange' ? '#C2410C' : 'var(--color-primary)')
        : 'var(--color-text-muted)',
      cursor: 'default',
    }}>
      {label}
    </div>
  );
}
