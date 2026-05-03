import { useCallback, useEffect, useMemo, useState } from "react";
import { Activity, BarChart3, Brain as BrainIcon, GraduationCap, Power, Radar, Sparkles } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { MOODS, type MoodKey } from "@/lib/moods";
import KeystrokePanel from "@/components/mood/KeystrokePanel";
import ManualMoodPicker from "@/components/mood/ManualMoodPicker";
import StudyTab from "@/components/mood/StudyTab";
import QuizTab from "@/components/mood/QuizTab";
import KeystrokeTestTab from "@/components/mood/KeystrokeTestTab";
import DashboardTab from "@/components/mood/DashboardTab";
import MoodOrb from "@/components/mood/MoodOrb";
import { useCamera } from "@/context/CameraContext";

interface Source {
  mood: MoodKey | null;
  confidence: number;
}

const Index = () => {
  const { cameraEnabled, setCameraEnabled, status, emotion, confidence, videoElement } = useCamera();
  const [face, setFace] = useState<Source>({ mood: null, confidence: 0 });
  const [keystroke, setKeystroke] = useState<Source>({ mood: null, confidence: 0 });
  const [manual, setManual] = useState<Source>({ mood: null, confidence: 100 });

  const onKey = useCallback((mood: MoodKey, confidence: number) => setKeystroke({ mood, confidence }), []);
  const onManual = useCallback((mood: MoodKey) => setManual({ mood, confidence: 100 }), []);

  useEffect(() => {
    if (emotion) {
      setFace({ mood: emotion, confidence });
    }
  }, [emotion, confidence]);

  const { finalMood, finalConfidence } = useMemo(() => {
    const weights: Array<[Source, number]> = [
      [manual, 0.5],
      [face, 0.3],
      [keystroke, 0.2],
    ];

    const tally: Record<string, number> = {};
    let totalConfidence = 0;
    let totalWeight = 0;

    for (const [source, weight] of weights) {
      if (!source.mood) continue;
      const score = weight * (source.confidence / 100);
      tally[source.mood] = (tally[source.mood] ?? 0) + score;
      totalConfidence += score;
      totalWeight += weight;
    }

    const entries = Object.entries(tally);
    if (!entries.length) {
      return { finalMood: MOODS.neutral, finalConfidence: 0 };
    }

    entries.sort((a, b) => b[1] - a[1]);
    const resolvedMood = MOODS[entries[0][0] as MoodKey] ?? MOODS.neutral;
    const resolvedConfidence = totalWeight > 0 ? Math.min(99, (totalConfidence / totalWeight) * 100) : 0;

    return { finalMood: resolvedMood, finalConfidence: resolvedConfidence };
  }, [face, keystroke, manual]);

  const sourceRows = [
    { label: "Self", ...manual },
    { label: "Vision", ...face },
    { label: "Typing", ...keystroke },
  ];

  return (
    <main className="min-h-screen px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto">
      <header className="mb-8 flex items-center justify-between flex-wrap gap-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-2xl flex items-center justify-center glass glow-ring">
            <BrainIcon className="w-6 h-6 text-cyan-300" />
          </div>
          <div>
            <h1 className="text-3xl md:text-4xl font-black tracking-tight">
              Mind<span className="text-gradient">Sync</span> AI
            </h1>
            <p className="text-xs md:text-sm muted">Personalized AI tutor · adapts to mood, typing, and face signals</p>
          </div>
        </div>
        <div className="glass px-4 py-2 rounded-full flex items-center gap-2 text-xs font-bold uppercase tracking-[0.2em]">
          <Activity className="w-3.5 h-3.5 text-cyan-300 animate-pulse" />
          System online
        </div>
      </header>

      <div className="space-y-4">
        <section className="panel p-5 fade-up">
          <div className="flex items-center justify-between gap-3 mb-4 flex-wrap">
            <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Live sense + fusion</div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setCameraEnabled(!cameraEnabled)}
                className={`px-3 py-2 rounded-full text-xs font-bold uppercase tracking-[0.18em] transition-all ${
                  cameraEnabled
                    ? "bg-green-500/20 text-green-600 hover:bg-green-500/30"
                    : "bg-red-500/20 text-red-600 hover:bg-red-500/30"
                }`}
                title={cameraEnabled ? "Click to disable camera" : "Click to enable camera"}
              >
                <Power size={14} className="inline mr-1" />
                {cameraEnabled ? "On" : "Off"}
              </button>
              <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold uppercase tracking-[0.18em] flex items-center gap-2">
                <Sparkles size={14} /> {status}
              </div>
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr] items-stretch">
            <div className="panel-inner p-3 overflow-hidden flex justify-center">
              <div className="w-full max-w-xl">{videoElement}</div>
            </div>

            <aside className="panel-inner p-4 flex flex-col gap-4">
              <div className="flex items-center gap-4">
                <MoodOrb mood={finalMood.key} confidence={finalConfidence} size={80} />
                <div>
                  <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Fusion result</div>
                  <h2 className="text-xl font-black mt-1">
                    {finalMood.emoji} {finalMood.label}
                  </h2>
                  <p className="muted text-sm mt-1">{finalMood.description}</p>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-2 text-sm font-bold">
                  <span>Confidence</span>
                  <span>{Math.round(finalConfidence)}%</span>
                </div>
                <div className="h-2 rounded-full bg-white/8 overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{ width: `${Math.min(100, finalConfidence)}%`, background: `hsl(${finalMood.hsl})` }}
                  />
                </div>
              </div>

              <div className="space-y-2">
                {sourceRows.map((source) => {
                  const sourceMood = source.mood ? MOODS[source.mood] : null;
                  const value = Math.max(0, Math.min(100, source.confidence));
                  return (
                    <div key={source.label} className="panel-inner px-3 py-2">
                      <div className="flex items-center justify-between gap-2 text-sm">
                        <span className="font-extrabold">{source.label}</span>
                        <span className="muted text-xs">{sourceMood ? sourceMood.label : "Idle"}</span>
                      </div>
                      <div className="h-1.5 rounded-full bg-white/8 overflow-hidden mt-2">
                        <div className="h-full rounded-full bg-cyan-400/80" style={{ width: `${value}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </aside>
          </div>
        </section>

        <Tabs defaultValue="sense" className="w-full">
            <TabsList className="panel p-2 grid grid-cols-4 gap-2">
              <TabsTrigger value="sense" className="rounded-xl px-2 py-3 text-xs font-bold uppercase tracking-[0.14em] data-[state=active]:bg-white/10 data-[state=active]:text-cyan-300">
                <div className="flex flex-col items-center gap-1"><Radar size={16} />Sense</div>
              </TabsTrigger>
              <TabsTrigger value="study" className="rounded-xl px-2 py-3 text-xs font-bold uppercase tracking-[0.14em] data-[state=active]:bg-white/10 data-[state=active]:text-cyan-300">
                <div className="flex flex-col items-center gap-1"><GraduationCap size={16} />Study</div>
              </TabsTrigger>
              <TabsTrigger value="quiz" className="rounded-xl px-2 py-3 text-xs font-bold uppercase tracking-[0.14em] data-[state=active]:bg-white/10 data-[state=active]:text-cyan-300">
                <div className="flex flex-col items-center gap-1"><BrainIcon size={16} />Quiz</div>
              </TabsTrigger>
              <TabsTrigger value="dash" className="rounded-xl px-2 py-3 text-xs font-bold uppercase tracking-[0.14em] data-[state=active]:bg-white/10 data-[state=active]:text-cyan-300">
                <div className="flex flex-col items-center gap-1"><BarChart3 size={16} />Stats</div>
              </TabsTrigger>
            </TabsList>

            <TabsContent value="sense" className="mt-6 space-y-6">
              <KeystrokePanel onDetect={onKey} />
              <KeystrokeTestTab />
              <ManualMoodPicker selected={manual.mood} onSelect={onManual} />
            </TabsContent>

            <TabsContent value="study" className="mt-6">
              <StudyTab finalMood={finalMood.key} />
            </TabsContent>

            <TabsContent value="quiz" className="mt-6">
              <QuizTab finalMood={finalMood.key} />
            </TabsContent>

            <TabsContent value="dash" className="mt-6">
              <DashboardTab />
            </TabsContent>
        </Tabs>
      </div>

      <footer className="mt-12 text-center text-xs muted tracking-[0.2em] uppercase">
        MindSync AI · multimodal mood-adaptive learning
      </footer>
    </main>
  );
};

export default Index;
