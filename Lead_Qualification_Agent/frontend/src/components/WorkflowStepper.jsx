/**
 * WorkflowStepper.jsx — Visual workflow progress indicator for the lead journey.
 * Shows which stages the lead has completed.
 */
import { Check } from 'lucide-react';

const STEPS = [
  { id: 'lead', label: 'Lead\nCreated' },
  { id: 'qualified', label: 'Qualification\nForm' },
  { id: 'scored', label: 'Lead\nScored' },
  { id: 'counseled', label: 'AI\nCounseling' },
  { id: 'escalated', label: 'Escalation\nCheck' },
  { id: 'followup', label: 'Follow-up\nSent' },
];

function getStepStatus(stepId, lead) {
  switch (stepId) {
    case 'lead': return 'completed';
    case 'qualified': return lead.is_qualified ? 'completed' : 'pending';
    case 'scored': return lead.is_scored ? 'completed' : (lead.is_qualified ? 'active' : 'pending');
    case 'counseled': return lead.has_conversation ? 'completed' : (lead.is_scored ? 'active' : 'pending');
    case 'escalated': return lead.is_escalated ? 'completed' : (lead.has_conversation ? 'active' : 'pending');
    case 'followup': return lead.has_followup ? 'completed' : (lead.has_conversation ? 'active' : 'pending');
    default: return 'pending';
  }
}

export default function WorkflowStepper({ lead }) {
  return (
    <div className="stepper">
      {STEPS.map((step, idx) => {
        const status = getStepStatus(step.id, lead);
        return (
          <div key={step.id} className={`step ${status}`}>
            <div className="step-circle">
              {status === 'completed' ? <Check size={14} strokeWidth={3} /> : idx + 1}
            </div>
            <div className="step-label" style={{ whiteSpace: 'pre-line' }}>
              {step.label}
            </div>
          </div>
        );
      })}
    </div>
  );
}
