/**
 * EscalationAlert.jsx — Displays an escalation warning banner when a lead is escalated.
 */
import { AlertTriangle } from 'lucide-react';

export default function EscalationAlert({ escalation }) {
  if (!escalation) return null;

  return (
    <div className="escalation-alert animate-fade-in">
      <div className="escalation-alert-icon">
        <AlertTriangle size={20} />
      </div>
      <div>
        <h4>🚨 Escalated to Human Counselor</h4>
        <p>
          <strong>Intent Detected:</strong> {escalation.trigger_intent} &nbsp;|&nbsp;
          <strong>Status:</strong> {escalation.status}
        </p>
        <p style={{ marginTop: '4px' }}>{escalation.reason}</p>
      </div>
    </div>
  );
}
