import { MOOD_LIST, type MoodKey } from "@/lib/moods";

interface ManualMoodPickerProps {
  selected: MoodKey | null;
  onSelect: (mood: MoodKey) => void;
}

const ManualMoodPicker = ({ selected, onSelect }: ManualMoodPickerProps) => (
  <section className="panel p-5 fade-up">
    <div className="flex items-center justify-between gap-4 mb-4">
      <div>
        <h2 className="text-xl font-black">Manual mood</h2>
        <p className="muted text-sm">Use this as the primary signal for fusion.</p>
      </div>
      <div className="px-3 py-2 rounded-full mood-chip text-xs font-bold uppercase tracking-[0.18em]">
        Self report
      </div>
    </div>

    <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
      {MOOD_LIST.map((mood) => {
        const active = selected === mood.key;
        return (
          <button
            key={mood.key}
            className="btn-secondary text-left transition-transform hover:-translate-y-0.5"
            style={{
              borderColor: active ? `hsla(${mood.hsl} / 0.75)` : undefined,
              background: active ? `hsla(${mood.hsl} / 0.16)` : undefined,
            }}
            onClick={() => onSelect(mood.key)}
          >
            <div className="text-lg">{mood.emoji}</div>
            <div className="font-extrabold mt-1">{mood.label}</div>
            <div className="text-xs opacity-75 mt-1 line-clamp-2">{mood.description}</div>
          </button>
        );
      })}
    </div>
  </section>
);

export default ManualMoodPicker;
