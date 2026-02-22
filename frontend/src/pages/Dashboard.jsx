import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { BookOpen, Calendar, TrendingUp, AlertCircle, PlayCircle, Layers } from 'lucide-react';
import { api } from '../api/api';
import { useAuth } from '../context/AuthContext';
import styles from './Dashboard.module.css';

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await api.cards.stats();
        setStats(data);
      } catch (error) {
        console.error("Failed to fetch stats", error);
        // Fallback stats for demo if API fails or returns empty
        setStats({
           total_words_studied: 0,
           cards_due_today: 0,
           retention_rate: 0,
           review_history: [] 
        });
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) return <div style={{padding: '2rem'}}></div>;

  // Mock data for chart if api doesn't return history or it's empty
  const chartData = (stats?.review_history && stats.review_history.length > 0) 
    ? stats.review_history 
    : [
        { date: 'Mon', count: 0 },
        { date: 'Tue', count: 0 },
        { date: 'Wed', count: 0 },
        { date: 'Thu', count: 0 },
        { date: 'Fri', count: 0 },
        { date: 'Sat', count: 0 },
        { date: 'Sun', count: 0 },
      ];

  const totalWords = stats?.total_words_studied || 0;
  const learnedPercentage = Math.min((totalWords / 2000) * 100, 100);

  const StatCard = ({ icon: Icon, label, value, color }) => (
    <div className={styles.statCard}>
      <div className={styles.statLabel} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Icon size={16} color={color} />
        {label}
      </div>
      <div className={styles.statValue}>{value}</div>
    </div>
  );

  return (
    <div>
      <div className={styles.header}>
        <h1 className={styles.title}>Welcome back, {user?.username}</h1>
        <p className={styles.subtitle}>You're doing great! Keep up the momentum.</p>
      </div>

      <div className={styles.progressSection}>
        <div className={styles.progressLabel}>
          <span>Course Progress</span>
          <span>{totalWords} / 2000 words</span>
        </div>
        <div className={styles.progressBarContainer}>
          <div 
            className={styles.progressBarFill} 
            style={{ width: `${learnedPercentage}%` }}
          ></div>
        </div>
      </div>

      <div className={styles.statsGrid}>
        <StatCard 
          icon={BookOpen} 
          label="Words Learned" 
          value={totalWords} 
          color="var(--color-primary)" 
        />
        <StatCard 
          icon={Calendar} 
          label="Due Today" 
          value={stats?.cards_due_today || 0} 
          color="var(--color-warning)" 
        />
        <StatCard 
          icon={TrendingUp} 
          label="Retention Rate" 
          value={`${Math.round((stats?.retention_rate || 0) * 100)}%`} 
          color="var(--color-success)" 
        />
        <StatCard 
          icon={Layers} 
          label="Streak" 
          value={`${stats?.streak_days || 0} days`} 
          color="var(--color-info)" 
        />
      </div>

      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>Activity</h2>
        <div className={styles.chartContainer}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
              <XAxis 
                dataKey="date" 
                axisLine={false} 
                tickLine={false} 
                tick={{fill: '#6B7280', fontSize: 12}} 
                dy={10}
              />
              <YAxis 
                axisLine={false} 
                tickLine={false} 
                tick={{fill: '#6B7280', fontSize: 12}} 
              />
              <Tooltip 
                cursor={{fill: '#F3F4F6'}}
                contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
              />
              <Bar dataKey="count" fill="var(--color-primary)" radius={[4, 4, 0, 0]} barSize={40} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className={styles.section}>
        <h2 className={styles.sectionTitle}>Quick Actions</h2>
        <div className={styles.actionsGrid}>
          <div className={styles.actionCard} onClick={() => navigate('/study?mode=new')}>
            <div className={styles.actionIcon}><PlayCircle size={24} /></div>
            <div className={styles.actionTitle}>Study New Words</div>
            <div className={styles.actionDesc}>Learn 10 new words</div>
          </div>
          <div className={styles.actionCard} onClick={() => navigate('/study?mode=review')}>
            <div className={styles.actionIcon}><Calendar size={24} /></div>
            <div className={styles.actionTitle}>Review Due Cards</div>
            <div className={styles.actionDesc}>Review your pending cards</div>
          </div>
          <div className={styles.actionCard} onClick={() => navigate('/study?mode=mixed')}>
            <div className={styles.actionIcon}><Layers size={24} /></div>
            <div className={styles.actionTitle}>Mixed Practice</div>
            <div className={styles.actionDesc}>A mix of new and review</div>
          </div>
          <div className={styles.actionCard} onClick={() => navigate('/study?mode=difficult')}>
            <div className={styles.actionIcon}><AlertCircle size={24} /></div>
            <div className={styles.actionTitle}>Difficult Words</div>
            <div className={styles.actionDesc}>Focus on words you struggle with</div>
          </div>
        </div>
      </div>
    </div>
  );
}
