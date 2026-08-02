/**
 * Chat.jsx — AI Counselor conversation interface (Stage 6).
 * 
 * Features:
 * - Full chat UI with typing indicators
 * - Real-time intent detection badges
 * - Persistent conversation memory (all history loaded on mount)
 * - Escalation notification on high-intent messages
 * - Course recommendation cards when AI recommends
 * - Auto-scroll to latest message
 */

import { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, Send, ChevronRight, Zap, BookOpen, AlertTriangle } from 'lucide-react';

import { leadsApi, chatApi } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const INTENT_STYLES = {
  'Exploring':             { bg: '#F9FAFB', color: '#6B7280', icon: '🔍' },
  'Interested':            { bg: '#EFF6FF', color: '#3B82F6', icon: '💡' },
  'Fee Negotiation':       { bg: '#FFFBEB', color: '#D97706', icon: '💰' },
  'Purchase Ready':        { bg: '#ECFDF5', color: '#059669', icon: '🚀' },
  'Human Assistance Needed': { bg: '#FEF2F2', color: '#DC2626', icon: '🆘' },
};

function IntentBadge({ intent }) {
  if (!intent) return null;
  const style = INTENT_STYLES[intent] || INTENT_STYLES['Exploring'];
  return (
    <div className="intent-badge" style={{ background: style.bg, color: style.color, border: `1px solid ${style.color}22` }}>
      {style.icon} {intent}
    </div>
  );
}

function CourseRecommendation({ course }) {
  if (!course) return null;
  return (
    <div style={{
      marginTop: 8, padding: '10px 14px',
      background: 'var(--color-primary-light)',
      border: '1px solid var(--color-primary)',
      borderRadius: 10,
      display: 'flex', alignItems: 'center', gap: 8,
    }}>
      <BookOpen size={14} color="var(--color-primary)" />
      <div>
        <div style={{ fontSize: 11, color: 'var(--color-primary)', fontWeight: 600 }}>Recommended Course</div>
        <div style={{ fontSize: 12, color: 'var(--color-text)', fontWeight: 700 }}>{course}</div>
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="chat-message assistant">
      <div className="message-avatar">A</div>
      <div className="message-content">
        <div className="typing-indicator">
          <div className="typing-dot" />
          <div className="typing-dot" />
          <div className="typing-dot" />
        </div>
      </div>
    </div>
  );
}

function formatTime(isoString) {
  const date = new Date(isoString);
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export default function Chat() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [lead, setLead] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [escalationNotif, setEscalationNotif] = useState(null);
  const [lastIntent, setLastIntent] = useState(null);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadChat = useCallback(async () => {
    setLoading(true);
    try {
      const [leadData, historyData] = await Promise.all([
        leadsApi.getById(id),
        chatApi.getHistory(id).catch(() => ({ messages: [], last_intent: null })),
      ]);
      setLead(leadData);
      setMessages(historyData.messages || []);
      setLastIntent(historyData.last_intent);

      // Start conversation if no messages exist yet
      if ((historyData.messages || []).length === 0) {
        const startData = await chatApi.startConversation(id);
        if (startData.greeting) {
          setMessages([{
            id: 0,
            role: 'assistant',
            content: startData.greeting,
            detected_intent: 'Exploring',
            created_at: new Date().toISOString(),
          }]);
        }
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { loadChat(); }, [loadChat]);
  useEffect(() => { scrollToBottom(); }, [messages, isTyping]);

  const handleSend = async () => {
    const text = inputText.trim();
    if (!text || sending) return;

    const userMsg = {
      id: Date.now(),
      role: 'user',
      content: text,
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputText('');
    setSending(true);
    setIsTyping(true);

    try {
      const response = await chatApi.sendMessage(id, text);
      setIsTyping(false);

      const aiMsg = {
        id: response.id || Date.now() + 1,
        role: 'assistant',
        content: response.message,
        detected_intent: response.intent,
        recommended_course: response.recommended_course,
        should_escalate: response.should_escalate,
        escalation_reason: response.escalation_reason,
        created_at: response.created_at || new Date().toISOString(),
      };

      setMessages((prev) => [...prev, aiMsg]);
      setLastIntent(response.intent);

      // Show escalation notification
      if (response.escalation_created) {
        setEscalationNotif({
          intent: response.intent,
          reason: response.escalation_reason,
        });
      }
    } catch (err) {
      setIsTyping(false);
      setMessages((prev) => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: `⚠️ I encountered a brief issue: ${err.message}. Please try again.`,
        created_at: new Date().toISOString(),
      }]);
    } finally {
      setSending(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Connecting to AI Counselor...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state">
        <h3>Connection Error</h3>
        <p>{error}</p>
        <button className="btn btn-primary mt-4" onClick={loadChat}>Retry</button>
      </div>
    );
  }

  const firstName = lead?.full_name?.split(' ')[0] || 'Student';

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 40px)' }}>
      {/* Breadcrumb */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16, fontSize: 13, color: 'var(--color-text-muted)', flexShrink: 0 }}>
        <Link to={`/leads/${id}`} style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--color-text-muted)' }}>
          <ArrowLeft size={14} /> {lead?.full_name}
        </Link>
        <ChevronRight size={14} />
        <span style={{ color: 'var(--color-text)', fontWeight: 600 }}>AI Counselor Chat</span>
        {lastIntent && (
          <span style={{ marginLeft: 'auto' }}>
            <IntentBadge intent={lastIntent} />
          </span>
        )}
      </div>

      {/* Escalation notification */}
      {escalationNotif && (
        <div className="escalation-alert animate-fade-in" style={{ marginBottom: 12, flexShrink: 0 }}>
          <Zap size={18} color="#F97316" />
          <div>
            <strong style={{ color: '#C2410C' }}>🚨 Escalated!</strong>
            <p style={{ color: '#9A3412', fontSize: 13 }}>
              Intent: <strong>{escalationNotif.intent}</strong> — {escalationNotif.reason}
            </p>
          </div>
          <button
            style={{ marginLeft: 'auto', background: 'none', color: '#9A3412', fontSize: 18, cursor: 'pointer', border: 'none' }}
            onClick={() => setEscalationNotif(null)}
          >×</button>
        </div>
      )}

      {/* Chat Container */}
      <div className="chat-container" style={{ flex: 1 }}>
        {/* Chat Header */}
        <div className="chat-header">
          <div className="chat-avatar">A</div>
          <div className="chat-header-info">
            <h3>Aisha — AI Admission Counselor</h3>
            <p>
              <span className="online-dot" /> Online · Counseling {firstName}
              {lead?.score && (
                <span style={{ marginLeft: 10 }}>
                  <StatusBadge classification={lead.score.classification} />
                </span>
              )}
            </p>
          </div>
          <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 10 }}>
            {lead?.is_escalated && (
              <div style={{
                display: 'flex', alignItems: 'center', gap: 6,
                padding: '4px 10px',
                background: '#FFF7ED',
                border: '1px solid #FED7AA',
                borderRadius: 20,
                fontSize: 12, color: '#C2410C', fontWeight: 600,
              }}>
                <AlertTriangle size={13} /> Escalated
              </div>
            )}
          </div>
        </div>

        {/* Messages Area */}
        <div className="chat-messages">
          {messages.map((msg, idx) => (
            <div key={msg.id || idx} className={`chat-message ${msg.role} animate-fade-in-up`}>
              <div className="message-avatar">
                {msg.role === 'assistant' ? 'A' : firstName[0]}
              </div>
              <div className="message-content">
                <div className="message-bubble">{msg.content}</div>
                {msg.role === 'assistant' && (
                  <>
                    {msg.detected_intent && <IntentBadge intent={msg.detected_intent} />}
                    {msg.recommended_course && <CourseRecommendation course={msg.recommended_course} />}
                  </>
                )}
                <div className="message-time">
                  {msg.created_at ? formatTime(msg.created_at) : ''}
                </div>
              </div>
            </div>
          ))}

          {isTyping && <TypingIndicator />}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="chat-input-area">
          {/* Quick prompts */}
          <div style={{ display: 'flex', gap: 8, marginBottom: 10, flexWrap: 'wrap' }}>
            {['Tell me about course fees', 'What placement support do you offer?', 'I work full time, can I manage?'].map((prompt) => (
              <button
                key={prompt}
                style={{
                  padding: '4px 12px',
                  borderRadius: 20,
                  border: '1px solid var(--color-border)',
                  background: 'var(--color-surface)',
                  fontSize: 12,
                  color: 'var(--color-text-secondary)',
                  cursor: 'pointer',
                  transition: 'all 0.15s',
                }}
                onMouseEnter={(e) => { e.target.style.borderColor = 'var(--color-primary)'; e.target.style.color = 'var(--color-primary)'; }}
                onMouseLeave={(e) => { e.target.style.borderColor = 'var(--color-border)'; e.target.style.color = 'var(--color-text-secondary)'; }}
                onClick={() => setInputText(prompt)}
              >
                {prompt}
              </button>
            ))}
          </div>

          <div className="chat-input-row">
            <textarea
              ref={inputRef}
              className="chat-input"
              placeholder={`Ask Aisha anything about our courses... (Enter to send)`}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
              disabled={sending}
            />
            <button
              className="chat-send-btn"
              onClick={handleSend}
              disabled={!inputText.trim() || sending}
            >
              {sending
                ? <div className="spinner" style={{ width: 16, height: 16, borderWidth: 2, borderColor: 'white', borderTopColor: 'transparent' }} />
                : <Send size={17} />}
            </button>
          </div>

          <div style={{ marginTop: 8, fontSize: 11, color: 'var(--color-text-muted)', textAlign: 'center' }}>
            Powered by Google Gemini AI · Conversation is saved automatically
          </div>
        </div>
      </div>
    </div>
  );
}
