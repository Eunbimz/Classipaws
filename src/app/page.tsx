"use client";

import React, { useState } from "react";
import { useAuth } from "@/contexts/AuthContext";
import { Navbar } from "@/components/layout/Navbar";
import { ClassificationFlow } from "@/components/classification/ClassificationFlow";
import { HistorySection } from "@/components/history/HistorySection";
import { AuthModal } from "@/components/auth/AuthModal";
import { Sparkles, UploadCloud, History } from "lucide-react";

export default function Home() {
  const { isAuthenticated } = useAuth();
  const [showHistory, setShowHistory] = useState(false);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);

  return (
    <>
      <Navbar onShowHistory={setShowHistory} showHistory={showHistory} />
      
      <main className="flex-1 w-full flex flex-col items-center">
        {!isAuthenticated ? (
          <div className="w-full max-w-6xl mx-auto px-4 py-16 flex flex-col items-center justify-center min-h-[calc(100vh-4rem)]">
            <div className="text-center max-w-3xl animate-in fade-in slide-in-from-bottom-8 duration-700">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-orange-100 text-primary font-medium text-sm mb-6 shadow-sm">
                <Sparkles className="w-4 h-4" />
                <span>AI-Powered Pet Classifier</span>
              </div>
              <h1 className="text-5xl sm:text-7xl font-extrabold text-slate-900 tracking-tight leading-tight mb-6">
                Is it a <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-400 to-orange-600">Dog</span> or a <span className="text-transparent bg-clip-text bg-gradient-to-r from-slate-600 to-slate-800">Cat</span>?
              </h1>
              <p className="text-xl text-slate-600 mb-10 leading-relaxed max-w-2xl mx-auto">
                Upload any image and let our advanced AI instantly determine if you're looking at a canine companion or a feline friend. Fast, accurate, and completely free.
              </p>
              
              <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                <button 
                  onClick={() => setIsAuthModalOpen(true)}
                  className="w-full sm:w-auto px-8 py-4 bg-primary hover:bg-primary-hover text-white text-lg font-bold rounded-2xl shadow-xl shadow-primary/20 hover:shadow-primary/40 hover:-translate-y-1 transition-all flex items-center justify-center gap-2"
                >
                  <UploadCloud className="w-5 h-5" />
                  Try it Now
                </button>
              </div>
            </div>

            {/* Decorative background elements */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-gradient-to-tr from-orange-200/40 to-slate-200/40 rounded-full blur-3xl -z-10 opacity-60"></div>
          </div>
        ) : (
          <div className="w-full max-w-5xl mx-auto px-4 py-8 flex flex-col min-h-[calc(100vh-4rem)]">
            {showHistory ? <HistorySection /> : <ClassificationFlow />}
          </div>
        )}
      </main>

      {/* Pass auth modal control to landing page button */}
      {!isAuthenticated && (
        <AuthModal isOpen={isAuthModalOpen} onClose={() => setIsAuthModalOpen(false)} />
      )}
    </>
  );
}
