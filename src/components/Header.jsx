import React, { useState, useEffect } from 'react';
import { Activity, ShieldCheck, Terminal, Cpu, Microscope } from 'lucide-react';

export default function Header({ activeTab, setActiveTab }) {
  const [time, setTime] = useState('');
  const [fps, setFps] = useState('119.8');

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      setTime(now.toISOString().substring(11, 19) + ' UTC');
    };
    updateClock();
    const interval = setInterval(updateClock, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="fixed top-0 left-0 right-0 z-50 bg-midnight-950/90 border-b border-white/10 backdrop-blur-md">
      <div className="max-w-[1720px] mx-auto px-4 md:px-8 h-16 flex items-center justify-between">
        
        {/* Left: Brand Identity & Live Status */}
        <div className="flex items-center gap-6">
          <a href="#" className="flex items-center gap-2 group">
            <div className="w-7 h-7 bg-midnight-800 border border-lime flex items-center justify-center relative">
              <span className="w-2 h-2 bg-lime" />
              <div className="corner-bracket-tl" />
              <div className="corner-bracket-br" />
            </div>
            <div className="flex items-baseline gap-1.5">
              <span className="font-heading text-lg font-bold tracking-tight text-white group-hover:text-lime transition-colors">
                MICROCOUNT
              </span>
              <span className="font-mono text-xs font-semibold px-1 py-0.2 bg-lime text-midnight-950">
                AI
              </span>
            </div>
          </a>

          {/* Instrument Diagnostic Tag */}
          <div className="hidden lg:flex items-center gap-2.5 pl-6 border-l border-white/10 font-mono text-[11px] text-neutral-400">
            <span className="flex items-center gap-1.5 text-lime">
              <span className="w-1.5 h-1.5 rounded-full bg-lime animate-pulse" />
              SYS-ONLINE
            </span>
            <span className="text-white/20">/</span>
            <span>NA 1.40 OIL</span>
            <span className="text-white/20">/</span>
            <span className="text-cobalt-bright">{time || '00:00:00 UTC'}</span>
          </div>
        </div>

        {/* Center: Live Instrument Telemetry */}
        <div className="hidden xl:flex items-center gap-8 font-mono text-[11px] text-neutral-400">
          <div className="flex items-center gap-2">
            <span className="text-neutral-500">LASER ENGINE:</span>
            <span className="text-white">λ 488nm SOLID</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-neutral-500">INFERENCE:</span>
            <span className="text-lime">14.2ms @ TENSOR</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-neutral-500">THROUGHPUT:</span>
            <span className="text-white">50k CELLS/SEC</span>
          </div>
        </div>

        {/* Right: Technical Section Navigation & Lab CTA */}
        <div className="flex items-center gap-4 md:gap-6">
          <nav className="hidden md:flex items-center gap-1 font-mono text-xs">
            <button
              onClick={() => {
                setActiveTab('overview');
                const el = document.getElementById('optical-pipeline');
                el?.scrollIntoView({ behavior: 'smooth' });
              }}
              className="px-3 py-1.5 text-neutral-400 hover:text-white hover:bg-white/5 transition-colors"
            >
              [01] OPTICS
            </button>
            <button
              onClick={() => {
                setActiveTab('overview');
                const el = document.getElementById('specimen-stream');
                el?.scrollIntoView({ behavior: 'smooth' });
              }}
              className="px-3 py-1.5 text-neutral-400 hover:text-white hover:bg-white/5 transition-colors"
            >
              [02] SPECIMENS
            </button>
            <button
              onClick={() => {
                setActiveTab('overview');
                const el = document.getElementById('benchmark-matrix');
                el?.scrollIntoView({ behavior: 'smooth' });
              }}
              className="px-3 py-1.5 text-neutral-400 hover:text-white hover:bg-white/5 transition-colors"
            >
              [03] BENCHMARK
            </button>
            <button
              onClick={() => {
                setActiveTab('overview');
                const el = document.getElementById('hardware-arch');
                el?.scrollIntoView({ behavior: 'smooth' });
              }}
              className="px-3 py-1.5 text-neutral-400 hover:text-white hover:bg-white/5 transition-colors"
            >
              [04] ARCHITECTURE
            </button>
          </nav>

          {/* Primary Scientific Workstation Trigger */}
          <button
            onClick={() => {
              setActiveTab('lab');
              window.scrollTo({ top: 0, behavior: 'smooth' });
            }}
            className={`font-mono text-xs font-semibold px-4 py-2 border transition-all duration-150 flex items-center gap-2 ${
              activeTab === 'lab'
                ? 'bg-lime text-midnight-950 border-lime shadow-[0_0_20px_rgba(204,255,0,0.3)]'
                : 'bg-midnight-900 border-lime/70 text-lime hover:bg-lime hover:text-midnight-950'
            }`}
          >
            <Microscope className="w-3.5 h-3.5" />
            <span>{activeTab === 'lab' ? 'AI LAB ACTIVE' : 'OPEN AI LAB'}</span>
          </button>
        </div>

      </div>
    </header>
  );
}
