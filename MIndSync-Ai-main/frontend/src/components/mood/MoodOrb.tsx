import type { MoodKey } from "@/lib/moods";
import { MOODS } from "@/lib/moods";

interface MoodOrbProps {
  mood: MoodKey;
  confidence?: number;
  size?: number;
}

const MoodOrb = ({ mood, confidence = 100, size = 180 }: MoodOrbProps) => {
  const data = MOODS[mood];
  const opacity = Math.max(0.35, Math.min(1, confidence / 100));

  return (
    <div
      className="float"
      style={{
        width: size,
        height: size,
        borderRadius: "999px",
        display: "grid",
        placeItems: "center",
        background: `radial-gradient(circle at 30% 30%, hsla(${data.hsl} / 0.95), hsla(${data.hsl} / 0.25) 55%, transparent 70%)`,
        border: `1px solid hsla(${data.hsl} / ${0.45 * opacity})`,
        boxShadow: `0 0 0 1px hsla(${data.hsl} / 0.25), 0 0 48px hsla(${data.hsl} / ${0.2 * opacity})`,
      }}
    >
      <div style={{ textAlign: "center" }}>
        <div style={{ fontSize: size * 0.26, lineHeight: 1 }}>{data.emoji}</div>
        <div style={{ fontWeight: 900, marginTop: 4 }}>{data.label}</div>
      </div>
    </div>
  );
};

export default MoodOrb;
