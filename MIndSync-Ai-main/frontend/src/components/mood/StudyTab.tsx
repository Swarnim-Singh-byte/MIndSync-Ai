import { useMemo, useState } from "react";
import { BookOpen, Loader2 } from "lucide-react";
import type { MoodKey } from "@/lib/moods";
import { MOODS } from "@/lib/moods";
import { ALL_INTERESTS } from "@/lib/tutor";
import MoodOrb from "./MoodOrb";
import { apiJson } from "@/lib/api";

interface StudyTabProps {
  finalMood: MoodKey;
}

interface StudyResponse {
  mood: {
    key: MoodKey;
    label: string;
    emoji: string;
    tone: string;
    bg: string;
    task_length: string;
  };
  explanation: string;
  break_suggestion: string;
  saved: boolean;
}

const StudyTab = ({ finalMood }: StudyTabProps) => {
  const [studentName, setStudentName] = useState("");
  const [feelingText, setFeelingText] = useState("");
  const [topic, setTopic] = useState("");
  const [selectedInterests, setSelectedInterests] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<StudyResponse | null>(null);
  const mood = useMemo(() => MOODS[finalMood], [finalMood]);

  const toggleInterest = (interest: string) => {
    setSelectedInterests((current) =>
      current.includes(interest) ? current.filter((value) => value !== interest) : [...current, interest],
    );
  };

  const runStudy = async () => {
    setLoading(true);
    try {
      const response = await apiJson<StudyResponse>("/api/study", {
        method: "POST",
        body: JSON.stringify({
          student_name: studentName,
          feeling_text: feelingText,
          topic,
          interests: selectedInterests,
          final_mood: finalMood,
          study_minutes: 30,
          quiz_score: 0,
        }),
      });
      setResult(response);
    } catch (error) {
      setResult(null);
      setFeelingText((current) => current || "");
      alert(error instanceof Error ? error.message : "Failed to generate study session");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="grid gap-6 lg:grid-cols-[1.05fr_0.95fr] fade-up">
      <div className="panel p-6 space-y-5">
        <div className="flex items-start justify-between gap-4">
          <div>
            <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Study tab</div>
            <h2 className="text-3xl font-black mt-2">Adaptive lesson builder</h2>
            <p className="muted text-sm mt-2">The backend personalizes the explanation using your current fused mood.</p>
          </div>
          <div className="hidden md:block">
            <MoodOrb mood={finalMood} confidence={100} size={112} />
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label>Your name</label>
            <input value={studentName} onChange={(event) => setStudentName(event.target.value)} placeholder="Swarn" />
          </div>
          <div>
            <label>What are you feeling?</label>
            <input value={feelingText} onChange={(event) => setFeelingText(event.target.value)} placeholder="exhausted but curious" />
          </div>
        </div>

        <div>
          <label>Topic to learn</label>
          <input value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="Photosynthesis, Python lists, or anything else" />
        </div>

        <div>
          <div className="flex items-center justify-between gap-4 mb-3">
            <label className="mb-0">Interests</label>
            <span className="text-xs muted">Used as analogies in the explanation</span>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
            {ALL_INTERESTS.map((interest) => {
              const active = selectedInterests.includes(interest);
              return (
                <button
                  key={interest}
                  type="button"
                  className="btn-secondary text-sm text-left"
                  style={{ background: active ? "rgba(56, 189, 248, 0.14)" : undefined }}
                  onClick={() => toggleInterest(interest)}
                >
                  {interest}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex flex-col md:flex-row gap-3">
          <button className="btn-primary flex items-center justify-center gap-2" onClick={runStudy} disabled={loading || !topic.trim()}>
            {loading ? <Loader2 size={16} className="animate-spin" /> : <BookOpen size={16} />}
            Generate lesson
          </button>
          <div className="panel-inner p-4 flex-1 text-sm">
            <div className="font-extrabold mb-1">Fusion mood</div>
            <div className="muted">{mood.emoji} {mood.label} · {mood.suggestion}</div>
          </div>
        </div>
      </div>

      <div className="panel p-6 space-y-4">
        <div className="flex items-center justify-between gap-4">
          <div>
            <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Result</div>
            <h3 className="text-2xl font-black mt-2">Session output</h3>
          </div>
          <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold">
            {finalMood} mode
          </div>
        </div>

        {result ? (
          <>
            <div className="panel-inner p-4">
              <div className="text-sm font-extrabold mb-2">Mood summary</div>
              <div className="muted text-sm">
                {result.mood.emoji} {result.mood.label} · {result.mood.tone}
              </div>
            </div>
            <div className="panel-inner p-4">
              <div className="text-sm font-extrabold mb-2">Explanation</div>
              <pre className="whitespace-pre-wrap text-sm leading-7 font-[inherit] m-0">{result.explanation}</pre>
            </div>
            <div className="panel-inner p-4">
              <div className="text-sm font-extrabold mb-2">Break suggestion</div>
              <p className="muted text-sm m-0 whitespace-pre-wrap">{result.break_suggestion}</p>
            </div>
          </>
        ) : (
          <div className="panel-inner p-6 text-center">
            <div className="text-5xl mb-3">🫧</div>
            <p className="muted text-sm">Your generated lesson will appear here after you choose a topic.</p>
          </div>
        )}
      </div>
    </section>
  );
};

export default StudyTab;
