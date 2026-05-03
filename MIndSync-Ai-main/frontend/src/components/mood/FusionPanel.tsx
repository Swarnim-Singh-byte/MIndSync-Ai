import { MOODS, type MoodKey } from "@/lib/moods";
import MoodOrb from "./MoodOrb";

interface Source {
  label: string;
  mood: MoodKey | null;
  confidence: number;
}

interface FusionPanelProps {
  sources: {
    face: Source;
    keystroke: Source;
    manual: Source;
  };
  finalMood: {
    key: MoodKey;
    label: string;
    emoji: string;
    hsl: string;
    description: string;
    suggestion: string;
  };
  finalConfidence: number;
  compact?: boolean;
}

const FusionPanel = ({ sources, finalMood, finalConfidence, compact = false }: FusionPanelProps) => {
  const sourceRows = [sources.manual, sources.face, sources.keystroke];
  const mood = MOODS[finalMood.key];

  if (compact) {
    return (
      <aside className="panel px-5 py-4 fade-up">
        <div className="flex items-center justify-between gap-4 flex-wrap">
          <div className="flex items-center gap-4">
            <MoodOrb mood={finalMood.key} confidence={finalConfidence} size={86} />
            <div>
              <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Fusion result</div>
              <h2 className="text-xl font-black mt-1">
                {finalMood.emoji} {finalMood.label}
              </h2>
              <p className="muted text-sm mt-1 max-w-2xl">{mood.description}</p>
            </div>
          </div>

          <div className="min-w-[220px] panel-inner p-4">
            <div className="flex items-center justify-between mb-2 text-sm font-bold">
              <span>Confidence</span>
              <span>{Math.round(finalConfidence)}%</span>
            </div>
            <div className="h-2 rounded-full bg-white/8 overflow-hidden">
              <div
                className="h-full rounded-full"
                style={{ width: `${Math.min(100, finalConfidence)}%`, background: `hsl(${mood.hsl})` }}
              />
            </div>
          </div>
        </div>
      </aside>
    );
  }

  return (
    <aside className="panel p-6 fade-up sticky top-6">
      <div className="flex flex-col items-center text-center gap-5">
        <MoodOrb mood={finalMood.key} confidence={finalConfidence} size={190} />
        <div>
          <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Fusion result</div>
          <h2 className="text-2xl font-black mt-2">{finalMood.emoji} {finalMood.label}</h2>
          <p className="muted text-sm mt-2 max-w-sm">{mood.description}</p>
        </div>
        <div className="w-full panel-inner p-4 text-left">
          <div className="flex items-center justify-between mb-2 text-sm font-bold">
            <span>Confidence</span>
            <span>{Math.round(finalConfidence)}%</span>
          </div>
          <div className="h-2 rounded-full bg-white/8 overflow-hidden">
            <div
              className="h-full rounded-full"
              style={{ width: `${Math.min(100, finalConfidence)}%`, background: `hsl(${mood.hsl})` }}
            />
          </div>
        </div>
        <div className="w-full space-y-3">
          {sourceRows.map((source) => {
            const sourceMood = source.mood ? MOODS[source.mood] : null;
            const value = Math.max(0, Math.min(100, source.confidence));
            return (
              <div key={source.label} className="panel-inner p-4">
                <div className="flex items-center justify-between gap-3 mb-2">
                  <div className="text-sm font-extrabold">{source.label}</div>
                  <div className="text-xs muted">{sourceMood ? sourceMood.label : "Idle"}</div>
                </div>
                <div className="h-2 rounded-full bg-white/8 overflow-hidden">
                  <div className="h-full rounded-full bg-cyan-400/80" style={{ width: `${value}%` }} />
                </div>
              </div>
            );
          })}
        </div>
        <div className="w-full panel-inner p-4 text-left">
          <div className="text-sm font-extrabold mb-1">Next action</div>
          <p className="muted text-sm">{mood.suggestion}</p>
        </div>
      </div>
    </aside>
  );
};

export default FusionPanel;
