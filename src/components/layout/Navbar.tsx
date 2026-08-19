"use client";

import React, { useState } from "react";
import { PawPrint, LogOut, History, LayoutDashboard } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { AuthModal } from "@/components/auth/AuthModal";

export function Navbar({ onShowHistory, showHistory }: { onShowHistory: (show: boolean) => void; showHistory: boolean }) {
  const { user, isAuthenticated, logout } = useAuth();
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);

  return (
    <>
      <nav className="sticky top-0 z-40 w-full bg-white/80 backdrop-blur-md border-b border-orange-100 shadow-sm">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <div 
            className="flex items-center gap-2 cursor-pointer group" 
            onClick={() => onShowHistory(false)}
          >
            <div className="bg-primary p-2 rounded-xl group-hover:bg-primary-hover transition-colors">
              <PawPrint className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-bold text-foreground tracking-tight">Classipaws</span>
          </div>

          <div className="flex items-center gap-4">
            {isAuthenticated ? (
              <>
                <button
                  onClick={() => onShowHistory(!showHistory)}
                  className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-slate-600 hover:text-primary hover:bg-primary-light/50 rounded-full transition-all"
                >
                  {showHistory ? <LayoutDashboard className="w-4 h-4" /> : <History className="w-4 h-4" />}
                  <span className="hidden sm:inline">{showHistory ? "Dashboard" : "History"}</span>
                </button>
                <div className="h-8 w-px bg-slate-200"></div>
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium text-slate-700 hidden sm:block">
                    {user?.name || user?.email}
                  </span>
                  <button
                    onClick={logout}
                    className="p-2 text-slate-400 hover:text-red-500 hover:bg-red-50 rounded-full transition-colors"
                    title="Log out"
                  >
                    <LogOut className="w-5 h-5" />
                  </button>
                </div>
              </>
            ) : (
              <button
                onClick={() => setIsAuthModalOpen(true)}
                className="px-6 py-2 bg-primary hover:bg-primary-hover text-white text-sm font-semibold rounded-full shadow-md hover:shadow-lg hover:-translate-y-0.5 transition-all"
              >
                Get Started
              </button>
            )}
          </div>
        </div>
      </nav>

      <AuthModal isOpen={isAuthModalOpen} onClose={() => setIsAuthModalOpen(false)} />
    </>
  );
}
