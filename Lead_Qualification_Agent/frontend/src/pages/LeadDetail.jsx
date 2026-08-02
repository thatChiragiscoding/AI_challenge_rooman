/**
 * LeadDetail.jsx — Full lead profile page with workflow navigation.
 * 
 * Shows: lead info, workflow stepper, qualification answers, score breakdown,
 * escalation status, follow-up message, and action buttons.
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  User, Mail, Phone, MapPin, ArrowLeft, MessageSquare,
  ClipboardList, ChevronRight, Send, AlertTriangle, Check
} from 'lucide-react';

import { leadsApi, followupApi, escalationApi } from '../services/api';
import StatusBadge from '../components/StatusBadge';
import ScoreGauge from '../components/ScoreGauge';
import WorkflowStepper from '../components/WorkflowStepper';
import EscalationAlert from '../components/EscalationAlert';

const SCORE_LABELS = {
  profession_score: 'Profession',
  goal_score: 'Goal',
  timeline_score: 'Timeline',
  concern_score: 'Concern',
  seriousness_score: 'Seriousness',
};

const MAX_SCORES = {
  profession_score: 20,
  goal_score: 30,
  timeline_score: 30,
  concern_score: 20,
  seriousness_score: 30,
};

export default function LeadDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [lead, setLead] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [generatingFollowup, setGeneratingFollowup] = useState(false);
  const [followupMsg, setFollowupMsg] = useState(null);

  const fetchLead = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await leadsApi.getById(id);
      setLead(data);
      if (data.followup) setFollowupMsg(data.followup.message);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchLead(); }, [id]);

  const handleGenerateFollowup = async () => {
    setGeneratingFollowup(true);
    try {
      const data = await followupApi.generate(id);
      setFollowupMsg(data.followup.message);
      fetchLead();
    } catch (err) {
      alert(err.message);
    } finally {
      setGeneratingFollowup(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Loading lead profile...</span>
      </div>
    );
  }

  if (error || !lead) {
    return (
      <div className="empty-state">
        <h3>Lead not found</h3>
        <p>{error}</p>
        <button className="btn btn-primary mt-4" onClick={() => navigate('/leads')}>Back to Leads</button>
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up">
      {/* Breadcrumb */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 20, fontSize: 13, color: 'var(--color-text-muted)' }}>
        <Link to="/leads" style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--color-text-muted)' }}>
          <ArrowLeft size={14} /> All Leads
        </Link>
        <ChevronRight size={14} />
        <span style={{ color: 'var(--color-text)', fontWeight: 600 }}>{lead.full_name}</span>
      </div>

      {/* Page Header */}
      <div className="page-header">
        <div className="page-header-left">
          <h1>{lead.full_name}</h1>
          <p style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span className="source-tag">{lead.lead_source}</span>
            <StatusBadge classification={lead.score?.classification} />
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          {lead.is_scored && !lead.has_conversation && (
            <button className="btn btn-primary" onClick={() => navigate(`/leads/${id}/chat`)}>
              <MessageSquare size={15} /> Start AI Counseling
            </button>
          )}
          {lead.has_conversation && (
            <button className="btn btn-outline" onClick={() => navigate(`/leads/${id}/chat`)}>
              <MessageSquare size={15} /> Continue Chat
            </button>
          )}
          {!lead.is_qualified && (
            <button className="btn btn-primary" onClick={() => navigate(`/leads/${id}/qualify`)}>
              <ClipboardList size={15} /> Start Qualification
            </button>
          )}
        </div>
      </div>

      {/* Escalation Alert */}
      {lead.escalation && <EscalationAlert escalation={lead.escalation} />}

      {/* Workflow Stepper */}
      <div className="card" style={{ marginBottom: 'var(--space-6)' }}>
        <div className="card-title" style={{ marginBottom: 'var(--space-5)' }}>Journey Progress</div>
        <WorkflowStepper lead={lead} />
      </div>

      {/* Main Content Grid */}
      <div className="lead-detail-grid">

        {/* Left Column — Lead Info */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

          {/* Contact Info Card */}
          <div className="card">
            <div className="card-title" style={{ marginBottom: 'var(--space-4)' }}>Contact Details</div>
            <InfoRow icon={<User size={15} />} label="Full Name" value={lead.full_name} />
            <InfoRow icon={<Mail size={15} />} label="Email" value={lead.email} />
            <InfoRow icon={<Phone size={15} />} label="Mobile" value={lead.mobile_number} />
            <InfoRow icon={<MapPin size={15} />} label="Lead Source" value={lead.lead_source} />
          </div>

          {/* Score Card */}
          {lead.score && (
            <div className="card">
              <div className="card-title" style={{ marginBottom: 'var(--space-4)' }}>Lead Score</div>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 20 }}>
                <ScoreGauge
                  score={lead.score.total_score}
                  classification={lead.score.classification}
                />
              </div>
              <div style={{ textAlign: 'center', marginBottom: 16 }}>
                <StatusBadge classification={lead.score.classification} />
              </div>
              <div className="score-breakdown">
                {Object.entries(SCORE_LABELS).map(([key, label]) => (
                  <div key={key} className="score-item">
                    <div className="score-item-label">{label}</div>
                    <div className="score-item-bar">
                      <div
                        className="score-item-fill"
                        style={{ width: `${(lead.score[key] / MAX_SCORES[key]) * 100}%` }}
                      />
                    </div>
                    <div className="score-item-value">{lead.score[key]}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Column — Qualification & Followup */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

          {/* Qualification Answers */}
          {lead.qualification ? (
            <div className="card">
              <div className="card-header">
                <div className="card-title">Qualification Answers</div>
                <span className="badge badge-success"><Check size={12} /> Completed</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <QualCard label="Profession" value={lead.qualification.profession} />
                <QualCard label="Primary Goal" value={lead.qualification.primary_goal} />
                <QualCard label="Start Timeline" value={lead.qualification.start_timeline} />
                <QualCard label="Main Concern" value={lead.qualification.main_concern} />
                <QualCard label="Seriousness" value={lead.qualification.seriousness_level} />
              </div>
            </div>
          ) : (
            <div className="card">
              <div className="card-title" style={{ marginBottom: 12 }}>Qualification Form</div>
              <div className="empty-state" style={{ padding: '24px 0' }}>
                <ClipboardList size={36} />
                <p>Not yet qualified</p>
                <button className="btn btn-primary btn-sm mt-4"
                  onClick={() => navigate(`/leads/${id}/qualify`)}>
                  Start Form
                </button>
              </div>
            </div>
          )}

          {/* Follow-up Section */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">Follow-up Message</div>
              {lead.is_scored && (
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={handleGenerateFollowup}
                  disabled={generatingFollowup}
                >
                  {generatingFollowup ? <><div className="spinner" style={{ width: 12, height: 12, borderWidth: 1.5 }} /> Generating...</> : <><Send size={13} /> {lead.followup ? 'Regenerate' : 'Generate'}</>}
                </button>
              )}
            </div>
            {followupMsg ? (
              <div>
                {lead.followup && (
                  <div style={{ marginBottom: 12, display: 'flex', gap: 8 }}>
                    <span className="badge badge-info">Template: {lead.followup.template_used}</span>
                    <span className="badge" style={{ background: 'var(--color-secondary)', color: 'var(--color-text-secondary)' }}>
                      {lead.followup.channel}
                    </span>
                  </div>
                )}
                <div style={{
                  background: 'var(--color-bg)',
                  border: '1px solid var(--color-border)',
                  borderRadius: 10,
                  padding: '14px 16px',
                  fontSize: 13,
                  whiteSpace: 'pre-wrap',
                  lineHeight: 1.7,
                  color: 'var(--color-text)',
                  maxHeight: 300,
                  overflowY: 'auto',
                }}>
                  {followupMsg}
                </div>
              </div>
            ) : (
              <div className="empty-state" style={{ padding: '24px 0' }}>
                <Send size={36} />
                <p>No follow-up generated yet</p>
                {!lead.is_scored && <p style={{ fontSize: 12, marginTop: 6 }}>Complete qualification first</p>}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function InfoRow({ icon, label, value }) {
  return (
    <div className="info-row">
      <div className="info-icon">{icon}</div>
      <div className="info-content">
        <div className="info-label">{label}</div>
        <div className="info-value">{value}</div>
      </div>
    </div>
  );
}

function QualCard({ label, value }) {
  return (
    <div style={{
      background: 'var(--color-bg)',
      border: '1px solid var(--color-border-light)',
      borderRadius: 10,
      padding: '12px 14px',
    }}>
      <div style={{ fontSize: 11, color: 'var(--color-text-muted)', fontWeight: 600, marginBottom: 4, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
        {label}
      </div>
      <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--color-text)' }}>{value}</div>
    </div>
  );
}
