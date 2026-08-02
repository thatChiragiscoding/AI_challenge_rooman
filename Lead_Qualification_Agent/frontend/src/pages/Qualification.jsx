/**
 * Qualification.jsx — MCQ qualification form (Stage 3).
 * 
 * 5-question multi-step form with animated progress.
 * Submits to backend → triggers rule-based scoring.
 * NO AI involved here.
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, ChevronRight, Check, ClipboardList } from 'lucide-react';

import { leadsApi, qualificationApi } from '../services/api';

const QUESTIONS = [
  {
    id: 'profession',
    question: 'What best describes you?',
    subtitle: 'Help us understand your professional background',
    options: ['Student', 'Working Professional', 'Freelancer', 'Business Owner'],
    icons: ['🎓', '💼', '🖥️', '🏢'],
  },
  {
    id: 'primary_goal',
    question: 'What is your primary goal?',
    subtitle: 'What outcome are you looking to achieve?',
    options: ['Get a Job', 'Career Switch', 'Start Freelancing', 'Grow Business'],
    icons: ['💼', '🔄', '💻', '📈'],
  },
  {
    id: 'start_timeline',
    question: 'When do you plan to start learning?',
    subtitle: 'This helps us with batch scheduling and offers',
    options: ['Immediately', 'Within 1 Month', 'Within 3 Months', 'Just Exploring'],
    icons: ['⚡', '📅', '🗓️', '🔍'],
  },
  {
    id: 'main_concern',
    question: 'What concerns you the most?',
    subtitle: 'We\'ll make sure to address your specific concern',
    options: ['Course Fees', 'Time Availability', 'Job Opportunities', 'Need More Information'],
    icons: ['💰', '⏰', '🎯', 'ℹ️'],
  },
  {
    id: 'seriousness_level',
    question: 'How serious are you about joining?',
    subtitle: 'Be honest — it helps us serve you better',
    options: ['Ready To Join', 'Need Counseling', 'Comparing Institutes', 'Just Browsing'],
    icons: ['🚀', '💬', '⚖️', '👀'],
  },
];

export default function Qualification() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [lead, setLead] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    leadsApi.getById(id)
      .then(setLead)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id]);

  const currentQ = QUESTIONS[currentStep];
  const currentAnswer = answers[currentQ?.id];
  const progress = ((currentStep + 1) / QUESTIONS.length) * 100;

  const handleSelect = (option) => {
    setAnswers((prev) => ({ ...prev, [currentQ.id]: option }));
  };

  const handleNext = () => {
    if (currentStep < QUESTIONS.length - 1) {
      setCurrentStep((s) => s + 1);
    } else {
      handleSubmit();
    }
  };

  const handleBack = () => {
    if (currentStep > 0) setCurrentStep((s) => s - 1);
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      const data = await qualificationApi.submit(id, answers);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Loading qualification form...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state">
        <h3>Error</h3>
        <p>{error}</p>
      </div>
    );
  }

  // Success state
  if (result) {
    const { score } = result;
    const classColor = score.classification === 'HOT' ? '#EF4444' : score.classification === 'WARM' ? '#F59E0B' : '#6366F1';
    const classEmoji = score.classification === 'HOT' ? '🔥' : score.classification === 'WARM' ? '🌤️' : '❄️';

    return (
      <div className="animate-fade-in-up" style={{ maxWidth: 580, margin: '0 auto' }}>
        <div className="card" style={{ textAlign: 'center', padding: 'var(--space-10)' }}>
          <div style={{
            width: 80, height: 80, borderRadius: '50%',
            background: `${classColor}18`,
            border: `3px solid ${classColor}`,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 36, margin: '0 auto var(--space-5)'
          }}>
            {classEmoji}
          </div>
          <h2 style={{ fontSize: 24, fontWeight: 800, marginBottom: 8 }}>
            Qualification Complete!
          </h2>
          <p style={{ color: 'var(--color-text-secondary)', marginBottom: 24 }}>
            {lead?.full_name} has been scored and classified.
          </p>

          <div style={{
            display: 'inline-flex', alignItems: 'center', gap: 12,
            padding: '14px 28px',
            borderRadius: 16,
            background: `${classColor}12`,
            border: `2px solid ${classColor}30`,
            marginBottom: 24,
          }}>
            <div>
              <div style={{ fontSize: 13, color: 'var(--color-text-muted)', marginBottom: 4 }}>Lead Score</div>
              <div style={{ fontSize: 40, fontWeight: 900, color: classColor, lineHeight: 1 }}>
                {score.total_score}
              </div>
              <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>out of 130</div>
            </div>
            <div style={{ width: 1, height: 60, background: `${classColor}30` }} />
            <div>
              <div style={{ fontSize: 13, color: 'var(--color-text-muted)', marginBottom: 4 }}>Classification</div>
              <div style={{ fontSize: 22, fontWeight: 800, color: classColor }}>
                {score.classification} LEAD
              </div>
            </div>
          </div>

          {/* Score Breakdown */}
          <div style={{ textAlign: 'left', marginBottom: 28 }}>
            {[
              ['Profession', score.profession_score, 20],
              ['Goal', score.goal_score, 30],
              ['Timeline', score.timeline_score, 30],
              ['Concern', score.concern_score, 20],
              ['Seriousness', score.seriousness_score, 30],
            ].map(([label, val, max]) => (
              <div key={label} className="score-item" style={{ marginBottom: 8 }}>
                <div className="score-item-label">{label}</div>
                <div className="score-item-bar">
                  <div className="score-item-fill" style={{
                    width: `${(val / max) * 100}%`,
                    background: `linear-gradient(90deg, ${classColor}99, ${classColor})`
                  }} />
                </div>
                <div className="score-item-value" style={{ color: classColor }}>{val}</div>
              </div>
            ))}
          </div>

          <div style={{ display: 'flex', gap: 12 }}>
            <button className="btn btn-secondary w-full"
              onClick={() => navigate(`/leads/${id}`)}>
              View Profile
            </button>
            <button className="btn btn-primary w-full"
              onClick={() => navigate(`/leads/${id}/chat`)}>
              <MessageIcon /> Start AI Counseling
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up" style={{ maxWidth: 620, margin: '0 auto' }}>
      {/* Breadcrumb */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 20, fontSize: 13, color: 'var(--color-text-muted)' }}>
        <Link to={`/leads/${id}`} style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--color-text-muted)' }}>
          <ArrowLeft size={14} /> {lead?.full_name}
        </Link>
        <ChevronRight size={14} />
        <span style={{ color: 'var(--color-text)', fontWeight: 600 }}>Qualification Form</span>
      </div>

      <div className="card">
        {/* Header */}
        <div style={{ marginBottom: 'var(--space-6)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
            <ClipboardList size={20} color="var(--color-primary)" />
            <h2 style={{ fontSize: 20, fontWeight: 700 }}>Qualification Form</h2>
          </div>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: 13 }}>
            Hello {lead?.full_name?.split(' ')[0]}! Answer 5 quick questions to help us personalize your learning journey.
          </p>
        </div>

        {/* Progress */}
        <div style={{ marginBottom: 'var(--space-6)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 12, fontWeight: 600, color: 'var(--color-primary)' }}>
              Question {currentStep + 1} of {QUESTIONS.length}
            </span>
            <span style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>
              {Math.round(progress)}% complete
            </span>
          </div>
          <div className="progress-bar-container">
            <div className="progress-bar" style={{ width: `${progress}%` }} />
          </div>
          <div className="qual-progress" style={{ marginTop: 12, justifyContent: 'center' }}>
            {QUESTIONS.map((_, i) => (
              <div key={i} className={`qual-step-dot ${i < currentStep ? 'done' : i === currentStep ? 'active' : ''}`} />
            ))}
          </div>
        </div>

        {/* Question */}
        <div style={{ marginBottom: 'var(--space-6)', animation: 'fadeInUp 0.3s ease' }} key={currentStep}>
          <h3 style={{ fontSize: 18, fontWeight: 700, marginBottom: 6 }}>
            {currentQ.question}
          </h3>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: 13, marginBottom: 20 }}>
            {currentQ.subtitle}
          </p>

          {/* Options Grid */}
          <div className="mcq-options">
            {currentQ.options.map((option, i) => (
              <label key={option} className="mcq-option">
                <input
                  type="radio"
                  name={currentQ.id}
                  value={option}
                  checked={currentAnswer === option}
                  onChange={() => handleSelect(option)}
                />
                <div className="mcq-option-label">
                  <div className="mcq-radio-dot" />
                  <span style={{ fontSize: 18 }}>{currentQ.icons[i]}</span>
                  <span>{option}</span>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Navigation */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <button
            className="btn btn-secondary"
            onClick={handleBack}
            disabled={currentStep === 0}
          >
            <ArrowLeft size={15} /> Back
          </button>

          <button
            className="btn btn-primary"
            onClick={handleNext}
            disabled={!currentAnswer || submitting}
          >
            {submitting ? (
              <><div className="spinner" style={{ width: 14, height: 14, borderWidth: 1.5 }} /> Processing...</>
            ) : currentStep === QUESTIONS.length - 1 ? (
              <><Check size={15} /> Submit & Score</>
            ) : (
              <>Next <ArrowRight size={15} /></>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

function MessageIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
    </svg>
  );
}
