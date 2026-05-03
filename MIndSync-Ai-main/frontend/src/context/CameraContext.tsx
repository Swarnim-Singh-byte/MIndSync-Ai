import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import type { MoodKey } from "@/lib/moods";
import { apiJson } from "@/lib/api";

interface FaceResponse {
  emotion: MoodKey | null;
  confidence: number;
  action?: string;
}

interface CameraContextType {
  cameraEnabled: boolean;
  setCameraEnabled: (enabled: boolean) => void;
  status: string;
  emotion: MoodKey | null;
  confidence: number;
  videoElement: React.ReactNode;
}

const CameraContext = createContext<CameraContextType | undefined>(undefined);

export const CameraProvider = ({ children }: { children: React.ReactNode }) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [status, setStatus] = useState("Camera idle");
  const [emotion, setEmotion] = useState<MoodKey | null>(null);
  const [confidence, setConfidence] = useState(0);
  const [cameraEnabled, setCameraEnabled] = useState(() => {
    try {
      const saved = localStorage.getItem("webcam_enabled");
      return saved !== null ? JSON.parse(saved) : true;
    } catch {
      return true;
    }
  });

  const setVideoRef = useCallback((node: HTMLVideoElement | null) => {
    videoRef.current = node;

    if (node && streamRef.current) {
      node.srcObject = streamRef.current;
      void node.play().catch(() => {
        // The stream is still attached; playback may resume after the browser paints.
      });
    }
  }, []);

  // Save camera state to localStorage
  useEffect(() => {
    try {
      localStorage.setItem("webcam_enabled", JSON.stringify(cameraEnabled));
    } catch {
      // localStorage unavailable
    }
  }, [cameraEnabled]);

  // Start/stop camera based on cameraEnabled state
  useEffect(() => {
    let active = true;
    let backoff = 1000;

    const attachStreamHandlers = (stream: MediaStream) => {
      stream.addEventListener?.("inactive", () => {
        setStatus("Camera stream inactive");
      });
      stream.getTracks().forEach((track) => {
        track.onended = () => {
          setStatus("Camera track ended");
        };
      });
    };

    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "user", width: { ideal: 320 }, height: { ideal: 240 } },
          audio: false,
        });
        if (!active || !cameraEnabled) {
          stream.getTracks().forEach((track) => track.stop());
          return false;
        }
        streamRef.current = stream;
        attachStreamHandlers(stream);
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }
        setStatus("Camera active");
        return true;
      } catch (err) {
        setStatus("Camera permission denied or unavailable");
        return false;
      }
    };

    if (!cameraEnabled) {
      // Stop camera if disabled
      streamRef.current?.getTracks().forEach((track) => track.stop());
      setStatus("Camera disabled");
      return;
    }

    // Start camera with retry logic
    void (async () => {
      const ok = await startCamera();
      if (!ok) {
        const retryLoop = async () => {
          if (!active || !cameraEnabled) return;
          await new Promise((r) => setTimeout(r, backoff));
          backoff = Math.min(backoff * 2, 30000);
          const ok2 = await startCamera();
          if (!ok2) await retryLoop();
        };
        void retryLoop();
      }
    })();

    return () => {
      active = false;
      streamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, [cameraEnabled]);

  // Continuous emotion detection loop (runs in background)
  useEffect(() => {
    if (!cameraEnabled) return;

    let consecutiveFailures = 0;
    const interval = window.setInterval(async () => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (!video || !canvas || video.videoWidth === 0 || video.videoHeight === 0) return;

      try {
        const targetWidth = 320;
        const aspect = video.videoHeight / video.videoWidth;
        const targetHeight = Math.max(240, Math.round(targetWidth * aspect));
        canvas.width = targetWidth;
        canvas.height = targetHeight;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;
        ctx.drawImage(video, 0, 0, targetWidth, targetHeight);

        const payload = canvas.toDataURL("image/jpeg", 0.6);
        const result = await apiJson<FaceResponse>("/api/face-mood", {
          method: "POST",
          body: JSON.stringify({ face_image_data_url: payload }),
        });

        if (result && result.emotion) {
          consecutiveFailures = 0;
          setEmotion(result.emotion);
          setConfidence(result.confidence ?? 0);
          setStatus(`Live face: ${result.emotion} (${Math.round(result.confidence ?? 0)}%)`);
        } else {
          consecutiveFailures += 1;
          setStatus("Face detection warming up...");
        }
      } catch (err) {
        consecutiveFailures += 1;
        setStatus("Face detection error — retrying...");
      }

      // If too many consecutive failures, restart
      if (consecutiveFailures >= 3) {
        window.clearInterval(interval);
        setStatus("Pausing analyzer after repeated errors; will try to restart camera.");
        streamRef.current?.getTracks().forEach((t) => t.stop());
        setTimeout(async () => {
          try {
            const stream = await navigator.mediaDevices.getUserMedia({
              video: { facingMode: "user", width: { ideal: 320 }, height: { ideal: 240 } },
              audio: false,
            });
            streamRef.current = stream;
            if (videoRef.current) {
              videoRef.current.srcObject = stream;
              await videoRef.current.play();
            }
            setStatus("Camera reconnected");
          } catch {
            setStatus("Reconnect failed; camera unavailable");
          }
        }, 5000);
      }
    }, 10000);

    return () => window.clearInterval(interval);
  }, [cameraEnabled]);

  return (
    <CameraContext.Provider
      value={{
        cameraEnabled,
        setCameraEnabled,
        status,
        emotion,
        confidence,
        videoElement: (
          <video
            ref={setVideoRef}
            className="w-full rounded-2xl aspect-video object-cover bg-black/40 ring-1 ring-white/10 shadow-lg"
            playsInline
            muted
          />
        ),
      }}
    >
      {/* Hidden canvas for emotion detection */}
      <canvas ref={canvasRef} className="hidden" />
      {children}
    </CameraContext.Provider>
  );
};

export const useCamera = () => {
  const context = useContext(CameraContext);
  if (!context) {
    throw new Error("useCamera must be used within CameraProvider");
  }
  return context;
};
