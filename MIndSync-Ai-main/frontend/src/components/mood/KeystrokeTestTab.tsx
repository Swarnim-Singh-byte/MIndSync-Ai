import { useMemo, useRef, useState } from "react";
import type { KeyboardEvent } from "react";

const classify = (wpm: number, backspaceRate: number, pause: number) => {
  if (wpm < 20 && pause > 1500) return { label: "Sad", emoji: "😔", color: "#F9A825" };
  if (backspaceRate > 0.25 && wpm < 35) return { label: "Frustrated", emoji: "😤", color: "#FB8C00" };
  if (wpm < 25 && backspaceRate > 0.15) return { label: "Anxious", emoji: "😰", color: "#8E24AA" };
  if (wpm > 55 && backspaceRate < 0.08) return { label: "Focused", emoji: "🎯", color: "#1E88E5" };
  if (wpm > 65) return { label: "Happy", emoji: "😄", color: "#43A047" };
  return { label: "Focused", emoji: "🎯", color: "#1E88E5" };
};

const KeystrokeTestTab = () => {
  const start = useRef(Date.now());
  const last = useRef(Date.now());
  const keys = useRef(0);
  const backs = useRef(0);
  const pauses = useRef<number[]>([]);
  const [value, setValue] = useState("");
  const [snapshot, setSnapshot] = useState({ wpm: 0, bsr: 0, pause: 0 });

  const mood = useMemo(() => classify(snapshot.wpm, snapshot.bsr, snapshot.pause), [snapshot]);

  const onKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    const now = Date.now();
    const gap = now - last.current;
    if (gap > 100 && gap < 8000) pauses.current.push(gap);
    last.current = now;
    keys.current += 1;
    if (event.key === "Backspace") backs.current += 1;
  };

  const onTick = () => {
    const elapsedMinutes = Math.max(1 / 60, (Date.now() - start.current) / 60000);
    const wpm = Math.round((keys.current / 5) / elapsedMinutes);
    const bsr = keys.current > 0 ? backs.current / keys.current : 0;
    const pause = pauses.current.length ? Math.round(pauses.current.reduce((sum, value) => sum + value, 0) / pauses.current.length) : 0;
    setSnapshot({ wpm, bsr, pause });
  };

  return (
    <section className="panel p-6 fade-up space-y-5">
      <div>
        <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Keystroke test tab</div>
        <h2 className="text-3xl font-black mt-2">Standalone typing analyzer</h2>
        <p className="muted text-sm mt-2">This is a quick diagnostic surface for the typing mood rules.</p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">WPM</div>
          <div className="text-3xl font-black mt-2">{snapshot.wpm}</div>
        </div>
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">Backspace</div>
          <div className="text-3xl font-black mt-2">{Math.round(snapshot.bsr * 100)}%</div>
        </div>
        <div className="panel-inner p-4">
          <div className="text-[0.7rem] uppercase tracking-[0.22em] muted font-bold">Avg pause</div>
          <div className="text-3xl font-black mt-2">{snapshot.pause || "—"}</div>
        </div>
      </div>

      <div className="panel-inner p-4">
        <label htmlFor="keystroke-test">Type here</label>
        <textarea
          id="keystroke-test"
          value={value}
          onChange={(event) => setValue(event.target.value)}
          onKeyDown={onKeyDown}
          onKeyUp={onTick}
          placeholder="Type freely and watch the mood rules update..."
        />
      </div>

      <div className="panel-inner p-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <div className="text-sm font-extrabold">Detected mood</div>
          <div className="muted text-sm">{mood.emoji} {mood.label}</div>
        </div>
        <div className="h-3 flex-1 rounded-full overflow-hidden bg-white/8">
          <div className="h-full rounded-full" style={{ width: `${Math.min(100, Math.max(10, snapshot.wpm))}%`, background: mood.color }} />
        </div>
      </div>
    </section>
  );
};

export default KeystrokeTestTab;
