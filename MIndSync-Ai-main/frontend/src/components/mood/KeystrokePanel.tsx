import { useEffect, useMemo, useRef, useState } from "react";
import type { KeyboardEvent } from "react";
import { Keyboard } from "lucide-react";
import type { MoodKey } from "@/lib/moods";

interface KeystrokePanelProps {
  onDetect: (mood: MoodKey, confidence: number) => void;
}

const classifyTyping = (wpm: number, backspaceRate: number): { mood: MoodKey; confidence: number; hint: string } => {
  if (wpm > 65 && backspaceRate < 0.08) return { mood: "happy", confidence: 68, hint: "fast + confident" };
  if (wpm > 55 && backspaceRate < 0.08) return { mood: "focused", confidence: 75, hint: "clean steady typing" };
  if (wpm < 25 && backspaceRate > 0.15) return { mood: "anxious", confidence: 65, hint: "slow + editing" };
  if (backspaceRate > 0.25 && wpm < 35) return { mood: "frustrated", confidence: 72, hint: "high backspaces" };
  if (wpm < 20) return { mood: "sad", confidence: 58, hint: "slow start" };
  return { mood: "focused", confidence: 55, hint: "balanced" };
};

const KeystrokePanel = ({ onDetect }: KeystrokePanelProps) => {
  const startedAt = useRef(Date.now());
  const lastAt = useRef(Date.now());
  const keys = useRef(0);
  const backspaces = useRef(0);
  const pauses = useRef<number[]>([]);
  const [text, setText] = useState("");
  const [metrics, setMetrics] = useState({ wpm: 0, bsr: 0, pause: 0 });

  const { mood, confidence, hint } = useMemo(() => classifyTyping(metrics.wpm, metrics.bsr), [metrics]);

  useEffect(() => {
    onDetect(mood, confidence);
  }, [confidence, mood, onDetect]);

  useEffect(() => {
    const interval = window.setInterval(() => {
      const elapsedMinutes = Math.max(1 / 60, (Date.now() - startedAt.current) / 60000);
      const wpm = Math.round((keys.current / 5) / elapsedMinutes);
      const bsr = keys.current > 0 ? backspaces.current / keys.current : 0;
      const pause = pauses.current.length
        ? Math.round(pauses.current.reduce((sum, value) => sum + value, 0) / pauses.current.length)
        : 0;
      setMetrics({ wpm, bsr, pause });
      const current = classifyTyping(wpm, bsr);
      onDetect(current.mood, current.confidence);
    }, 500);

    return () => window.clearInterval(interval);
  }, [onDetect]);

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    const now = Date.now();
    const gap = now - lastAt.current;
    if (gap > 100 && gap < 8000) {
      pauses.current.push(gap);
    }
    lastAt.current = now;
    keys.current += 1;
    if (event.key === "Backspace") backspaces.current += 1;
  };

  return (
    <section className="panel p-5 fade-up">
      <div className="flex items-start justify-between gap-4 mb-4">
        <div>
          <h2 className="text-xl font-black">Typing signal</h2>
          <p className="muted text-sm">The textarea feeds a lightweight keystroke heuristic in real time.</p>
        </div>
        <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold uppercase tracking-[0.18em] flex items-center gap-2">
          <Keyboard size={14} /> {hint}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3 mb-4">
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">WPM</div>
          <div className="text-3xl font-black mt-2">{metrics.wpm}</div>
        </div>
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">Backspace</div>
          <div className="text-3xl font-black mt-2">{Math.round(metrics.bsr * 100)}%</div>
        </div>
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">Avg pause</div>
          <div className="text-3xl font-black mt-2">{metrics.pause || "—"}</div>
        </div>
      </div>

      <div className="panel-inner p-4">
        <label htmlFor="typing-sample">Type here</label>
        <textarea
          id="typing-sample"
          value={text}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type freely to generate a typing mood..."
        />
      </div>

      <div className="mt-4 text-sm muted">
        Current typing mood: <span className="font-bold text-white">{mood}</span> · confidence {confidence}%
      </div>
    </section>
  );
};

export default KeystrokePanel;
