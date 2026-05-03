import { useState } from "react";
import { BarChart3, Loader2 } from "lucide-react";
import { apiJson } from "@/lib/api";

interface DashboardResponse {
  student_name: string;
  stats: {
    sessions: number;
    total_xp: number;
    avg_score: number;
    badge: { emoji: string; name: string } | null;
    mood_history: string[];
  };
}

const DashboardTab = () => {
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DashboardResponse | null>(null);

  const loadStats = async () => {
    setLoading(true);
    try {
      const response = await apiJson<DashboardResponse>(`/api/dashboard/${encodeURIComponent(name)}`);
      setResult(response);
    } catch (error) {
      alert(error instanceof Error ? error.message : "Failed to load stats");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel p-6 fade-up space-y-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Dashboard tab</div>
          <h2 className="text-3xl font-black mt-2">Progress and badges</h2>
          <p className="muted text-sm mt-2">The backend persists sessions and computes XP automatically.</p>
        </div>
        <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold uppercase tracking-[0.18em] flex items-center gap-2">
          <BarChart3 size={14} /> Stats
        </div>
      </div>

      <div className="flex flex-col md:flex-row gap-3">
        <input value={name} onChange={(event) => setName(event.target.value)} placeholder="Your name" />
        <button className="btn-primary flex items-center justify-center gap-2 md:min-w-44" onClick={loadStats} disabled={loading || !name.trim()}>
          {loading ? <Loader2 size={16} className="animate-spin" /> : <BarChart3 size={16} />}
          Load stats
        </button>
      </div>

      {!result ? (
        <div className="panel-inner p-6 text-center">
          <div className="text-5xl mb-3">🏅</div>
          <p className="muted text-sm">Enter a name to view completed sessions, XP, and badge progress.</p>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          <div className="panel-inner p-4">
            <div className="text-sm font-extrabold mb-3">Totals</div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="muted">Sessions</span><span className="font-bold">{result.stats.sessions}</span></div>
              <div className="flex justify-between"><span className="muted">XP</span><span className="font-bold">{result.stats.total_xp}</span></div>
              <div className="flex justify-between"><span className="muted">Average score</span><span className="font-bold">{result.stats.avg_score}</span></div>
            </div>
          </div>
          <div className="panel-inner p-4">
            <div className="text-sm font-extrabold mb-3">Badge</div>
            <div className="text-3xl font-black">
              {result.stats.badge ? `${result.stats.badge.emoji} ${result.stats.badge.name}` : "Locked"}
            </div>
            <p className="muted text-sm mt-3">
              Mood history: {result.stats.mood_history.length ? result.stats.mood_history.join(" · ") : "No sessions yet"}
            </p>
          </div>
        </div>
      )}
    </section>
  );
};

export default DashboardTab;
