import { useEffect } from "react";
import { Sparkles, Power } from "lucide-react";
import type { MoodKey } from "@/lib/moods";
import { useCamera } from "@/context/CameraContext";

interface WebcamPanelProps {
  onDetect: (mood: MoodKey, confidence: number) => void;
}

const WebcamPanel = ({ onDetect }: WebcamPanelProps) => {
  const { cameraEnabled, setCameraEnabled, status, emotion, confidence, videoElement } = useCamera();

  // Call onDetect whenever emotion changes
  useEffect(() => {
    if (emotion) {
      onDetect(emotion, confidence);
    }
  }, [emotion, confidence, onDetect]);

  return (
    <section className="panel p-5 fade-up">
      <div className="flex items-center justify-end gap-2 mb-4">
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

      <div>
        <div className="panel-inner p-3 overflow-hidden flex justify-center">
          <div className="w-full max-w-sm">
            {videoElement}
          </div>
        </div>
      </div>
    </section>
  );
};

export default WebcamPanel;
