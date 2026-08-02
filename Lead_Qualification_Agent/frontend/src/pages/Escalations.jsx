/**
 * Escalations.jsx — Admin view of all escalated leads.
 * 
 * Shows all leads that have been escalated to human counselors.
 * Allows resolving escalations.
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Zap, RefreshCw, Check, ExternalLink } from 'lucide-react';

import { escalationApi } from '../services/api';

const INTENT_COLORS = {
  'Purchase Ready': { bg: '#ECFDF5', color: '#059669', border: '#A7F3D0' },
  'Fee Negotiation': { bg: '#FFFBEB', color: '#D97706', border: '#FDE68A' },
  'Human Assistance Needed': { bg: '#FEF2F2', color: '#DC2626', border: '#FECACA' },
  'Manual': { bg: '#F5F3FF', color: '#7C3AED', border: '#DDD6FE' },
};

export default function Escalations() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [resolving, setResolving] = useState(null);
  const navigate = useNavigate();

  const fetchEscalations = async () => {
    setLoading(true);
    try {
      const result = await escalationApi.listAll();
      setData(result);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchEscalations(); }, []);

  const handleResolve = async (leadId, id) => {
    setResolving(id);
    try {
      await escalationApi.resolve(leadId);
      fetchEscalations();
    } catch (e) {
      alert(e.message);
    } finally {
      setResolving(null);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Loading escalations...</span>
      </div>
    );
  }

  const escalations = data?.escalations || [];

  return (
    <div className="animate-fade-in-up">
      <div className="page-header">
        <div className="page-header-left">
          <h1>🚨 Escalated Leads</h1>
          <p>{escalations.length} leads requiring human counselor attention</p>
        </div>
        <button className="btn btn-secondary" onClick={fetchEscalations}>
          <RefreshCw size={15} /> Refresh
        </button>
      </div>

      {escalations.length === 0 ? (
        <div className="card">
          <div className="empty-state">
            <Zap size={48} />
            <h3>No escalations</h3>
            <p>When AI detects high-intent leads, they'll appear here for human follow-up.</p>
          </div>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {escalations.map((esc) => {
            const intentStyle = INTENT_COLORS[esc.trigger_intent] || INTENT_COLORS['Manual'];
            return (
              <div key={esc.id} className="card animate-fade-in" style={{
                borderLeft: `4px solid ${intentStyle.color}`,
                display: 'flex',
                alignItems: 'center',
                gap: 'var(--space-5)',
                flexWrap: 'wrap',
              }}>
                {/* Lead info */}
                <div style={{ flex: 1, minWidth: 200 }}>
                  <div style={{ fontWeight: 700, fontSize: 16 }}>{esc.lead_name}</div>
                  <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>{esc.lead_email}</div>
                </div>

                {/* Intent */}
                <div>
                  <div style={{
                    display: 'inline-flex', alignItems: 'center', gap: 6,
                    padding: '5px 12px',
                    borderRadius: 20,
                    background: intentStyle.bg,
                    border: `1px solid ${intentStyle.border}`,
                    fontSize: 12, fontWeight: 700,
                    color: intentStyle.color,
                  }}>
                    <Zap size={12} /> {esc.trigger_intent}
                  </div>
                </div>

                {/* Reason */}
                <div style={{ flex: 2, minWidth: 200 }}>
                  <div style={{ fontSize: 11, color: 'var(--color-text-muted)', marginBottom: 3, textTransform: 'uppercase', fontWeight: 600 }}>Reason</div>
                  <div style={{ fontSize: 13, color: 'var(--color-text)' }}>{esc.reason}</div>
                </div>

                {/* Status */}
                <div>
                  <span style={{
                    padding: '4px 10px',
                    borderRadius: 20,
                    background: esc.status === 'resolved' ? 'var(--color-success-bg)' : 'var(--color-warning-bg)',
                    color: esc.status === 'resolved' ? 'var(--color-success)' : 'var(--color-warning)',
                    fontSize: 12, fontWeight: 600,
                    border: `1px solid ${esc.status === 'resolved' ? '#A7F3D0' : '#FDE68A'}`,
                  }}>
                    {esc.status === 'resolved' ? '✓ Resolved' : '⏳ Pending'}
                  </span>
                </div>

                {/* Time */}
                <div style={{ fontSize: 12, color: 'var(--color-text-muted)', minWidth: 100 }}>
                  {new Date(esc.escalated_at).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: '2-digit' })}
                </div>

                {/* Actions */}
                <div style={{ display: 'flex', gap: 8 }}>
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={() => navigate(`/leads/${esc.lead_id}`)}
                  >
                    <ExternalLink size={13} /> Profile
                  </button>
                  {esc.status !== 'resolved' && (
                    <button
                      className="btn btn-outline btn-sm"
                      onClick={() => handleResolve(esc.lead_id, esc.id)}
                      disabled={resolving === esc.id}
                    >
                      {resolving === esc.id
                        ? <div className="spinner" style={{ width: 12, height: 12, borderWidth: 1.5 }} />
                        : <><Check size={13} /> Resolve</>}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
