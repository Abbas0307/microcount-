import React, { useState, useEffect } from 'react';
import Nav from './components/Nav';
import Hero from './components/Hero';
import SectionScience from './components/SectionScience';
import SectionSpecimens from './components/SectionSpecimens';
import SectionWorkflow from './components/SectionWorkflow';
import SectionAnalytics from './components/SectionAnalytics';
import SectionAbout from './components/SectionAbout';
import AiLab from './components/AiLab';
import Footer from './components/Footer';
import ErrorBoundary from './components/ErrorBoundary';

// ─── App Root Component ───────────────────────────────────────────────────────
export default function App() {
  const [activeTab, setActiveTab] = useState('overview'); // 'overview' | 'lab'

  // Hash route listener and smooth-scroll resolution
  useEffect(() => {
    const handleHashSync = () => {
      const rawHash = window.location.hash.toLowerCase().replace(/^#\/?/, '').trim();
      if (!rawHash) return;

      // Supported overview sections: #home, #science, #specimens, #workflow (#how-it-works), #analytics, #about
      if (rawHash === 'ai-lab-section' || rawHash === 'ai-lab' || rawHash === 'lab') {
        setActiveTab('lab');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else {
        setActiveTab('overview');
        // Allow overview sections to mount before scrolling
        setTimeout(() => {
          let targetId = rawHash;
          if (rawHash === 'workflow') targetId = 'workflow';
          let el = document.getElementById(targetId);
          if (!el && rawHash === 'workflow') {
            el = document.getElementById('how-it-works');
          }
          if (el) {
            el.scrollIntoView({ behavior: 'smooth' });
          } else if (rawHash === 'home') {
            window.scrollTo({ top: 0, behavior: 'smooth' });
          }
        }, 80);
      }
    };

    // Process on initial mount
    handleHashSync();

    // Listen for hash changes (e.g. back/forward navigation or URL edits)
    window.addEventListener('hashchange', handleHashSync);
    return () => window.removeEventListener('hashchange', handleHashSync);
  }, []);

  const handleOpenLab = () => {
    window.location.hash = '#ai-lab-section';
    setActiveTab('lab');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleBackToOverview = () => {
    window.location.hash = '#home';
    setActiveTab('overview');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        color: '#18211F',
        fontFamily: "'Inter', 'Manrope', system-ui, sans-serif",
        overflowX: 'hidden',
      }}
    >
      {/* Global Minimal Navigation */}
      <Nav
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onOpenLab={handleOpenLab}
      />

      {activeTab === 'overview' ? (
        <main>
          {/* Hero — Full Viewport with Live Three.js 3D Scientific Environment */}
          <ErrorBoundary>
            <Hero onOpenLab={handleOpenLab} />
          </ErrorBoundary>

          {/* Section 01 — The Science */}
          <ErrorBoundary>
            <SectionScience />
          </ErrorBoundary>

          {/* Section 02 — Specimens (Fibres, Fragments, Films, Beads) */}
          <ErrorBoundary>
            <SectionSpecimens />
          </ErrorBoundary>

          {/* Section 03 — How It Works (Real 7-Step Workflow) */}
          <ErrorBoundary>
            <SectionWorkflow onOpenLab={handleOpenLab} />
          </ErrorBoundary>

          {/* Section 04 — Analytics (Particle Size Distribution & Counts) */}
          <ErrorBoundary>
            <SectionAnalytics />
          </ErrorBoundary>

          {/* Section 05 — About (Biology for Engineers Interdisciplinary Foundations) */}
          <ErrorBoundary>
            <SectionAbout />
          </ErrorBoundary>

          {/* Minimal Editorial Footer */}
          <Footer onOpenLab={handleOpenLab} />
        </main>
      ) : (
        /* Section 04 — AI Lab Full Software Workstation */
        <ErrorBoundary>
          <AiLab onBackToOverview={handleBackToOverview} />
        </ErrorBoundary>
      )}
    </div>
  );
}
