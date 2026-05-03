import { useState } from "react";
import { Brain, Loader2, RotateCcw } from "lucide-react";
import type { MoodKey } from "@/lib/moods";
import { apiJson } from "@/lib/api";

interface QuizTabProps {
  finalMood: MoodKey;
}

interface QuizResponse {
  topic: string;
  mood: MoodKey;
  questions: Array<{
    question: string;
    options: string[];
    answer: number;
  }>;
}

const QuizTab = ({ finalMood }: QuizTabProps) => {
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<QuizResponse | null>(null);

  const generate = async () => {
    setLoading(true);
    try {
      const response = await apiJson<QuizResponse>("/api/quiz", {
        method: "POST",
        body: JSON.stringify({ topic, mood: finalMood }),
      });
      setResult(response);
    } catch (error) {
      alert(error instanceof Error ? error.message : "Failed to generate quiz");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel p-6 fade-up space-y-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-[0.28em] muted font-bold">Quiz tab</div>
          <h2 className="text-3xl font-black mt-2">Mood-aware quiz generator</h2>
          <p className="muted text-sm mt-2">The same mood fusion state can steer quiz tone and pacing.</p>
        </div>
        <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold uppercase tracking-[0.18em] flex items-center gap-2">
          <Brain size={14} /> {finalMood}
        </div>
      </div>

      <div className="flex flex-col md:flex-row gap-3">
        <input value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="Python lists, Photosynthesis, ..." />
        <button className="btn-primary flex items-center justify-center gap-2 md:min-w-48" onClick={generate} disabled={loading || !topic.trim()}>
          {loading ? <Loader2 size={16} className="animate-spin" /> : <RotateCcw size={16} />}
          Generate quiz
        </button>
      </div>

      {!result ? (
        <div className="panel-inner p-6 text-center">
          <div className="text-5xl mb-3">🧠</div>
          <p className="muted text-sm">Enter a topic above to get a mood-aware question set.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {result.questions.map((question, index) => (
            <div key={index} className="panel-inner p-4">
              <div className="font-extrabold mb-3">Q{index + 1}. {question.question}</div>
              <div className="grid gap-2 md:grid-cols-2">
                {question.options.map((option, optionIndex) => {
                  const correct = optionIndex === question.answer;
                  return (
                    <div
                      key={option}
                      className="rounded-2xl px-4 py-3 text-sm"
                      style={{
                        background: correct ? "rgba(74, 222, 128, 0.12)" : "rgba(255, 255, 255, 0.04)",
                        border: `1px solid ${correct ? "rgba(74, 222, 128, 0.35)" : "rgba(255, 255, 255, 0.07)"}`,
                      }}
                    >
                      {correct ? "✓ " : ""}{option}
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
};

export default QuizTab;
