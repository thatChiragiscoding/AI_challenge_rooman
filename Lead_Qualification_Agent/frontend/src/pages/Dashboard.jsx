/**
 * Dashboard.jsx — Admin analytics dashboard (Stage: Critical Improvement 3).
 * 
 * Shows: total leads, classification breakdown, escalations, conversations,
 * follow-ups pending, lead source chart, and recent leads table.
 * 
 * No AI — all data from SQL aggregations via /api/dashboard/stats.
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import {
  Users, Flame, TrendingUp, Snowflake, Zap,
  MessageSquare, Bell, Activity, RefreshCw
} from 'lucide-react';

import { dashboardApi, leadsApi } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const COLORS = {
  HOT: '#EF4444',
  WARM: '#F59E0B',
  COLD: '#6366F1',
  Unqualified: '#9CA3AF',
};

const SOURCE_COLORS = ['#5B8DEF', '#A8D5BA', '#F59E0B', '#EF4444', '#6366F1'];

function StatCard({ icon, label, value, accent, iconBg, iconColor }) {
  return (
    <div className="stat-card" style={{ '--stat-accent': accent, '--stat-icon-bg': iconBg, '--stat-icon-color': iconColor }}>
      <div className="stat-icon">{icon}</div>
      <div className="stat-content">
        <div className="stat-value">{value}</div>
        <div className="stat-label">{label}</div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [recentLeads, setRecentLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [statsData, leadsData] = await Promise.all([
        dashboardApi.getStats(),
        leadsApi.getAll(),
      ]);
      setStats(statsData);
      setRecentLeads(leadsData.slice(0, 8));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" style={{ width: 36, height: 36 }} />
        <span>Loading dashboard...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty-state">
        <h3>Failed to load dashboard</h3>
        <p>{error}</p>
        <button className="btn btn-primary mt-4" onClick={fetchData}>Try Again</button>
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up">
      {/* Header */}
      <div className="page-header">
        <div className="page-header-left">
          <h1>Admin Dashboard</h1>
          <p>Lead pipeline overview and analytics</p>
        </div>
        <button className="btn btn-secondary" onClick={fetchData}>
          <RefreshCw size={15} /> Refresh
        </button>
      </div>

      {/* Stats Cards */}
      <div className="stats-grid">
        <StatCard icon={<Users size={22} />} label="Total Leads" value={stats.total_leads}
          accent="#5B8DEF" iconBg="#EBF1FD" iconColor="#5B8DEF" />
        <StatCard icon={<Flame size={22} />} label="Hot Leads 🔥" value={stats.hot_leads}
          accent="#EF4444" iconBg="#FEF2F2" iconColor="#EF4444" />
        <StatCard icon={<TrendingUp size={22} />} label="Warm Leads 🌤️" value={stats.warm_leads}
          accent="#F59E0B" iconBg="#FFFBEB" iconColor="#F59E0B" />
        <StatCard icon={<Snowflake size={22} />} label="Cold Leads ❄️" value={stats.cold_leads}
          accent="#6366F1" iconBg="#EEF2FF" iconColor="#6366F1" />
        <StatCard icon={<Zap size={22} />} label="Escalated" value={stats.escalated_leads}
          accent="#F97316" iconBg="#FFF7ED" iconColor="#F97316" />
        <StatCard icon={<MessageSquare size={22} />} label="Active Chats" value={stats.active_conversations}
          accent="#10B981" iconBg="#ECFDF5" iconColor="#10B981" />
        <StatCard icon={<Bell size={22} />} label="Follow-ups Pending" value={stats.followups_pending}
          accent="#8B5CF6" iconBg="#F5F3FF" iconColor="#8B5CF6" />
        <StatCard icon={<Activity size={22} />} label="Unqualified" value={stats.unqualified_leads}
          accent="#9CA3AF" iconBg="#F9FAFB" iconColor="#9CA3AF" />
      </div>

      {/* Charts Row */}
      <div className="grid-2" style={{ marginBottom: 'var(--space-8)' }}>

        {/* Classification Pie */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">Lead Classification</div>
              <div className="card-subtitle">Distribution by quality</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie
                data={stats.classification_breakdown}
                dataKey="count"
                nameKey="classification"
                cx="50%"
                cy="50%"
                outerRadius={80}
                innerRadius={45}
                paddingAngle={3}
              >
                {stats.classification_breakdown.map((entry) => (
                  <Cell key={entry.classification} fill={COLORS[entry.classification]} />
                ))}
              </Pie>
              <Tooltip formatter={(val, name) => [val, name]} />
              <Legend
                iconType="circle"
                iconSize={10}
                formatter={(value) => (
                  <span style={{ fontSize: 12, color: '#6B7280' }}>{value}</span>
                )}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Lead Source Bar */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">Lead Sources</div>
              <div className="card-subtitle">Acquisition channel breakdown</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={stats.lead_source_breakdown} barSize={24}>
              <CartesianGrid strokeDasharray="3 3" stroke="#F0F2F5" vertical={false} />
              <XAxis
                dataKey="source"
                tick={{ fontSize: 11, fill: '#9CA3AF' }}
                tickLine={false}
                axisLine={false}
              />
              <YAxis tick={{ fontSize: 11, fill: '#9CA3AF' }} tickLine={false} axisLine={false} allowDecimals={false} />
              <Tooltip
                contentStyle={{ borderRadius: 10, border: '1px solid #E5E9F0', fontSize: 13 }}
              />
              <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                {stats.lead_source_breakdown.map((_, i) => (
                  <Cell key={i} fill={SOURCE_COLORS[i % SOURCE_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Leads Table */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">Recent Leads</div>
            <div className="card-subtitle">Latest leads in the pipeline</div>
          </div>
          <button className="btn btn-secondary btn-sm" onClick={() => navigate('/leads')}>
            View All
          </button>
        </div>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Source</th>
                <th>Status</th>
                <th>Score</th>
                <th>Qualified</th>
                <th>Counseled</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {recentLeads.map((lead) => (
                <tr key={lead.id}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{lead.full_name}</div>
                    <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>{lead.email}</div>
                  </td>
                  <td>
                    <span className="source-tag">{lead.lead_source}</span>
                  </td>
                  <td>
                    <StatusBadge classification={lead.classification} />
                  </td>
                  <td>
                    {lead.total_score !== null
                      ? <span style={{ fontWeight: 700, color: 'var(--color-primary)' }}>{lead.total_score}</span>
                      : <span style={{ color: 'var(--color-text-muted)' }}>—</span>}
                  </td>
                  <td>
                    {lead.is_qualified
                      ? <span className="badge badge-success">✓ Done</span>
                      : <span style={{ color: 'var(--color-text-muted)', fontSize: 12 }}>Pending</span>}
                  </td>
                  <td>
                    {lead.has_conversation
                      ? <span className="badge badge-info">Active</span>
                      : <span style={{ color: 'var(--color-text-muted)', fontSize: 12 }}>—</span>}
                  </td>
                  <td>
                    <button
                      className="btn btn-outline btn-sm"
                      onClick={() => navigate(`/leads/${lead.id}`)}
                    >
                      Open
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
