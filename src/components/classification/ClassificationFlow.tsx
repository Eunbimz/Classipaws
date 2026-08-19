"use client";

import React, { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import {
  UploadCloud,
  Image as ImageIcon,
  CheckCircle,
  XCircle,
  RefreshCw,
  Loader2,
  Sparkles,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getToken } from "@/lib/api";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type FlowState = "idle" | "uploading" | "processing" | "result";

interface TopPrediction {
  breed: string;
  species: string;
  confidence: number;
}

interface PredictionResult {
  id: string;
  image_url: string;
  predicted_breed: string;
  species: string;
  confidence_score: number;
  top_predictions: TopPrediction[];
  created_at: string;
}

export function ClassificationFlow() {
  const [state, setState] = useState<FlowState>("idle");
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  /**
   * Upload the file to the backend using XMLHttpRequest for real
   * upload progress tracking, then display the ML prediction result.
   */
  const uploadAndPredict = useCallback((file: File) => {
    setPreviewUrl(URL.createObjectURL(file));
    setError(null);
    setState("uploading");
    setProgress(0);

    const formData = new FormData();
    formData.append("file", file);

    const xhr = new XMLHttpRequest();

    // ── Track real upload progress ──────────────────────
    xhr.upload.addEventListener("progress", (event) => {
      if (event.lengthComputable) {
        const pct = Math.round((event.loaded / event.total) * 100);
        setProgress(pct);
      }
    });

    // ── Upload complete → switch to processing state ────
    xhr.upload.addEventListener("load", () => {
      setProgress(100);
      setState("processing");
    });

    // ── Response received ───────────────────────────────
    xhr.addEventListener("load", () => {
      if (xhr.status === 201) {
        const data: PredictionResult = JSON.parse(xhr.responseText);
        setResult(data);
        setState("result");
      } else {
        let detail = "We couldn't analyze this image. Please try again.";
        try {
          const errorBody = JSON.parse(xhr.responseText);
          detail = errorBody.detail || detail;
        } catch {
          // Non-JSON error response
        }
        setError(detail);
        setState("idle");
      }
    });

    // ── Network error ───────────────────────────────────
    xhr.addEventListener("error", () => {
      setError("Network error. Please check your connection and try again.");
      setState("idle");
    });

    xhr.open("POST", `${API_BASE_URL}/api/predict`);

    // Attach JWT token
    const token = getToken();
    if (token) {
      xhr.setRequestHeader("Authorization", `Bearer ${token}`);
    }

    xhr.send(formData);
  }, []);

  const onDrop = useCallback(
    (acceptedFiles: File[], fileRejections: unknown[]) => {
      if (Array.isArray(fileRejections) && fileRejections.length > 0) {
        setError("Please upload a valid image file (JPG, PNG, WebP) under 10MB.");
        return;
      }

      if (acceptedFiles.length > 0) {
        uploadAndPredict(acceptedFiles[0]);
      }
    },
    [uploadAndPredict]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "image/jpeg": [],
      "image/png": [],
      "image/webp": [],
    },
    maxSize: 10 * 1024 * 1024, // 10 MB
    multiple: false,
  });

  const resetFlow = () => {
    setState("idle");
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setProgress(0);
    setResult(null);
    setError(null);
  };

  return (
    <div className="w-full max-w-3xl mx-auto flex flex-col items-center">
      {/* Header */}
      <div className="text-center mb-10">
        <h2 className="text-3xl font-extrabold text-slate-900 mb-2">Identify your pet</h2>
        <p className="text-slate-500">
          Upload a picture and our AI will tell you its specific breed!
        </p>
      </div>

      {error && (
        <div className="w-full bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl mb-6 flex items-center gap-2 animate-in fade-in">
          <XCircle className="w-5 h-5 flex-shrink-0" />
          <p className="text-sm font-medium">{error}</p>
        </div>
      )}

      {/* IDLE STATE: Dropzone */}
      {state === "idle" && (
        <div
          {...getRootProps()}
          className={cn(
            "w-full h-80 rounded-3xl border-2 border-dashed flex flex-col items-center justify-center p-8 cursor-pointer transition-all duration-200 ease-out bg-white hover:bg-orange-50/50 group",
            isDragActive
              ? "border-primary bg-orange-50/80 scale-[1.02]"
              : "border-slate-200 hover:border-primary/50"
          )}
        >
          <input {...getInputProps()} />
          <div
            className={cn(
              "p-6 rounded-full bg-slate-50 mb-4 transition-colors duration-200",
              isDragActive ? "bg-orange-100" : "group-hover:bg-orange-100"
            )}
          >
            <UploadCloud
              className={cn(
                "w-10 h-10 transition-colors duration-200",
                isDragActive ? "text-primary" : "text-slate-400 group-hover:text-primary"
              )}
            />
          </div>
          <p className="text-lg font-semibold text-slate-700 mb-2 text-center">
            {isDragActive ? "Drop your image here!" : "Drag & drop an image here"}
          </p>
          <p className="text-sm text-slate-500 text-center max-w-xs">
            Supports JPG, PNG, and WebP up to 10MB. Or click to browse.
          </p>
        </div>
      )}

      {/* UPLOADING & PROCESSING STATE */}
      {(state === "uploading" || state === "processing") && (
        <div className="w-full bg-white rounded-3xl border border-slate-200 p-8 shadow-sm animate-in fade-in zoom-in-95 duration-300">
          <div className="flex flex-col items-center">
            {/* Preview Thumbnail */}
            <div className="w-32 h-32 rounded-2xl overflow-hidden shadow-md mb-8 relative border-4 border-white bg-slate-100">
              {previewUrl ? (
                <img src={previewUrl} alt="Preview" className="w-full h-full object-cover" />
              ) : (
                <ImageIcon className="w-10 h-10 text-slate-300 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
              )}
              {state === "uploading" && (
                <div className="absolute inset-0 bg-slate-900/40 flex items-center justify-center backdrop-blur-[2px]">
                  <span className="text-white font-bold">{Math.round(progress)}%</span>
                </div>
              )}
            </div>

            <div className="w-full max-w-md">
              {state === "uploading" ? (
                <>
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-sm font-semibold text-slate-700">
                      Uploading image...
                    </span>
                  </div>
                  <div className="h-3 w-full bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary rounded-full transition-all duration-100 ease-linear"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                </>
              ) : (
                <div className="flex flex-col items-center justify-center py-4">
                  <Loader2 className="w-10 h-10 text-primary animate-spin mb-4" />
                  <p className="text-lg font-semibold text-slate-700">
                    AI is analyzing your image...
                  </p>
                  <p className="text-sm text-slate-500 mt-1">
                    This usually takes just a second.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* RESULT STATE */}
      {state === "result" && result && (
        <div className="w-full bg-white rounded-3xl border border-slate-200 shadow-xl overflow-hidden animate-in fade-in zoom-in-95 duration-500">
          <div className="flex flex-col md:flex-row">
            {/* Image Side — show the S3 URL from the backend */}
            <div className="w-full md:w-1/2 h-64 md:h-full min-h-[400px] relative bg-slate-100">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={result.image_url}
                alt="Result"
                className="w-full h-full object-cover"
              />
            </div>

            {/* Result Side */}
            <div className="w-full md:w-1/2 p-6 md:p-8 flex flex-col relative">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-green-100 text-green-700 font-semibold text-xs tracking-wide uppercase mb-4 shadow-sm w-fit">
                <CheckCircle className="w-3.5 h-3.5" />
                Classification Complete
              </div>

              <h3 className="text-slate-500 text-sm font-semibold uppercase tracking-wider mb-2">
                Top Prediction
              </h3>
              <div className="flex items-center gap-3 mb-6">
                <span className="text-4xl md:text-5xl">
                  {result.species === "Dog" ? "🐶" : "🐱"}
                </span>
                <span className="text-3xl md:text-4xl font-extrabold text-slate-900 tracking-tight leading-tight">
                  {result.predicted_breed}
                </span>
              </div>
              
              {/* Top 3 List */}
              <div className="space-y-3 mb-8 w-full">
                {result.top_predictions.map((pred, idx) => (
                  <div key={idx} className={cn("p-3 rounded-xl border flex flex-col gap-1", idx === 0 ? "bg-orange-50 border-orange-200" : "bg-slate-50 border-slate-100")}>
                     <div className="flex justify-between items-center">
                        <span className={cn("font-semibold", idx === 0 ? "text-slate-900" : "text-slate-600 text-sm")}>
                          {pred.breed}
                        </span>
                        <span className={cn("font-bold", idx === 0 ? "text-primary" : "text-slate-500 text-sm")}>
                          {pred.confidence.toFixed(1)}%
                        </span>
                     </div>
                     <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
                        <div
                          className={cn("h-full rounded-full", idx === 0 ? "bg-gradient-to-r from-orange-400 to-primary" : "bg-slate-400")}
                          style={{ width: `${pred.confidence}%` }}
                        />
                     </div>
                  </div>
                ))}
              </div>

              <button
                onClick={resetFlow}
                className="w-full mt-auto py-4 bg-slate-900 hover:bg-slate-800 text-white font-bold rounded-2xl shadow-lg hover:shadow-xl transition-all flex items-center justify-center gap-2 group"
              >
                <RefreshCw className="w-5 h-5 group-hover:rotate-180 transition-transform duration-500" />
                Classify Another
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
