"use client";

import React, { useState, useEffect } from "react";
import { Clock, Trash2, Calendar, Loader2 } from "lucide-react";
import { fetchApi } from "@/lib/api";

type HistoryItem = {
  id: string;
  image_url: string;
  predicted_breed: string;
  species: string;
  confidence_score: number;
  created_at: string;
};

export function HistorySection() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch history from the backend on mount
  useEffect(() => {
    fetchApi<HistoryItem[]>("/api/history")
      .then(setHistory)
      .catch((err) => setError(err.message || "Failed to load history"))
      .finally(() => setIsLoading(false));
  }, []);

  const deleteItem = async (id: string) => {
    try {
      await fetchApi(`/api/history/${id}`, { method: "DELETE" });
      setHistory((prev) => prev.filter((item) => item.id !== id));
    } catch (err: unknown) {
      if (err instanceof Error) {
        setError(err.message);
      }
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat("en-US", {
      month: "short",
      day: "numeric",
      hour: "numeric",
      minute: "2-digit",
    }).format(date);
  };

  if (isLoading) {
    return (
      <div className="w-full flex flex-col items-center justify-center py-20 text-center animate-in fade-in">
        <Loader2 className="w-10 h-10 text-primary animate-spin mb-4" />
        <p className="text-slate-500 font-medium">Loading your history...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="w-full flex flex-col items-center justify-center py-20 text-center animate-in fade-in">
        <p className="text-red-600 font-medium">{error}</p>
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="w-full flex flex-col items-center justify-center py-20 text-center animate-in fade-in">
        <div className="w-24 h-24 bg-slate-100 rounded-full flex items-center justify-center mb-6">
          <Clock className="w-10 h-10 text-slate-300" />
        </div>
        <h3 className="text-2xl font-bold text-slate-800 mb-2">No History Yet</h3>
        <p className="text-slate-500 max-w-md">
          Your classification history will appear here once you start analyzing images.
        </p>
      </div>
    );
  }

  return (
    <div className="w-full max-w-5xl mx-auto animate-in fade-in duration-500">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-3xl font-extrabold text-slate-900 mb-2">Your History</h2>
          <p className="text-slate-500">Past classifications saved to your account.</p>
        </div>
        <div className="hidden sm:flex items-center gap-2 text-sm text-slate-500 bg-white px-4 py-2 rounded-full border border-slate-200 shadow-sm">
          <Calendar className="w-4 h-4" />
          <span>{history.length} items</span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {history.map((item) => (
          <div
            key={item.id}
            className="group relative bg-white rounded-3xl border border-slate-200 shadow-sm hover:shadow-xl transition-all duration-300 overflow-hidden flex flex-col"
          >
            {/* Image Thumbnail */}
            <div className="relative h-48 w-full bg-slate-100 overflow-hidden">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={item.image_url}
                alt={item.predicted_breed}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>

              <button
                onClick={() => deleteItem(item.id)}
                className="absolute top-3 right-3 p-2 bg-white/90 backdrop-blur text-slate-400 hover:text-red-500 hover:bg-white rounded-full opacity-0 group-hover:opacity-100 transition-all duration-200 shadow-sm"
                title="Delete from history"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>

            {/* Content */}
            <div className="p-5 flex-1 flex flex-col">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xl font-bold text-slate-900 line-clamp-1 flex items-center gap-2">
                  {item.species === "Dog" ? "🐶" : "🐱"} {item.predicted_breed}
                </span>
              </div>
              <div className="mb-4">
                 <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-bold bg-orange-100 text-primary">
                  {item.confidence_score.toFixed(1)}% Match
                </span>
              </div>

              <div className="mt-auto flex items-center gap-1.5 text-xs text-slate-400 font-medium pt-3 border-t border-slate-100">
                <Clock className="w-3.5 h-3.5" />
                {formatDate(item.created_at)}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
