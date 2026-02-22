import { Book, Clock, TrendingUp, Zap, CheckCircle } from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, color, subtext }) => (
  <div className="card flex flex-col gap-2">
    <div className="flex justify-between items-start">
      <span className="text-muted font-medium text-sm uppercase tracking-wider">{title}</span>
      <div className="p-2 rounded-full" style={{ backgroundColor: `${color}20`, color: color }}>
        <Icon size={20} />
      </div>
    </div>
    <div className="text-3xl font-bold">{value}</div>
    {subtext && <div className="text-sm text-muted">{subtext}</div>}
  </div>
);

const StatsCards = ({ stats }) => {
  if (!stats) return null;

  return (
    <div className="stats-grid">
      <StatCard 
        title="Words Learned" 
        value={stats.words_learned} 
        icon={Book} 
        color="#10B981" 
        subtext={`Total: ${stats.total_words}`}
      />
      <StatCard 
        title="Due Today" 
        value={stats.due_today} 
        icon={Clock} 
        color="#F59E0B" 
        subtext={`Tomorrow: ${stats.due_tomorrow}`}
      />
      <StatCard 
        title="Retention" 
        value={`${Math.round(stats.retention_rate * 100)}%`} 
        icon={TrendingUp} 
        color="#3B82F6" 
        subtext="Average Recall"
      />
      <StatCard 
        title="Streak" 
        value={stats.current_streak} 
        icon={Zap} 
        color="#FF6B00" 
        subtext="Days in a row"
      />
      <div className="card flex flex-col gap-2 md-col-span-2">
        <div className="flex justify-between items-start">
          <span className="text-muted font-medium text-sm uppercase tracking-wider">Activity</span>
          <div className="p-2 rounded-full" style={{ backgroundColor: '#8B5CF620', color: '#8B5CF6' }}>
            <CheckCircle size={20} />
          </div>
        </div>
        <div className="flex justify-between items-end mt-2">
           <div>
             <div className="text-3xl font-bold">{stats.reviews_today}</div>
             <div className="text-sm text-muted">Reviews today</div>
           </div>
           <div className="text-right">
             <div className="text-xl font-bold text-muted">{stats.total_reviews}</div>
             <div className="text-sm text-muted">Total reviews</div>
           </div>
        </div>
      </div>

      <style>{`
        .stats-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
          gap: var(--space-4);
          margin-bottom: var(--space-8);
        }
        @media (min-width: 768px) {
           .md-col-span-2 {
             grid-column: span 2;
           }
        }
      `}</style>
    </div>
  );
};

export default StatsCards;
