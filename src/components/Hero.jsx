import React from 'react';
import HeroScene from './HeroScene';

export default function Hero({ onOpenLab }) {
  const handleDiscoverScience = () => {
    const el = document.getElementById('science');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <section
      id="home"
      style={{
        position: 'relative',
        minHeight: '100vh',
        width: '100%',
        overflow: 'hidden',
        background: 'transparent',
        display: 'flex',
        alignItems: 'center',
      }}
    >
      {/* ─── Real 3D Three.js Scientific Environment ─── */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          zIndex: 0,
        }}
      >
        <HeroScene />
      </div>

      {/* ─── Content Overlay ─── */}
      <div
        style={{
          position: 'relative',
          zIndex: 10,
          width: '100%',
          maxWidth: '1440px',
          margin: '0 auto',
          padding: '120px 48px 80px',
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            maxWidth: '680px',
            pointerEvents: 'auto',
          }}
        >
          {/* Micro-label */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              padding: '4px 12px',
              backgroundColor: 'rgba(32, 243, 41, 0.15)',
              border: '1px solid rgba(32, 243, 41, 0.35)',
              borderRadius: '20px',
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.08em',
              color: '#128A17',
              fontWeight: 600,
              marginBottom: '28px',
            }}
          >
            <span
              style={{
                width: '6px',
                height: '6px',
                backgroundColor: '#20F329',
                borderRadius: '50%',
                display: 'inline-block',
              }}
            />
            AI-POWERED MICROSCOPY ANALYSIS PLATFORM
          </div>

          {/* Main Editorial Headline */}
          <h1
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontWeight: 800,
              fontSize: 'clamp(40px, 4.8vw, 72px)',
              lineHeight: 1.08,
              letterSpacing: '-0.03em',
              margin: '0 0 24px',
              color: '#18211F',
            }}
          >
            See the invisible.
            <br />
            <span style={{ color: '#128A17' }}>
              Measure the impact.
            </span>
          </h1>

          {/* Accurate Product Description */}
          <p
            style={{
              fontFamily: "'Plus Jakarta Sans', 'Inter', 'Manrope', sans-serif",
              fontSize: '16px',
              fontWeight: 400,
              color: '#57625E',
              lineHeight: 1.7,
              maxWidth: '580px',
              margin: '0 0 36px',
            }}
          >
            A high-precision environmental biology and microbiology workstation combining computer vision and deep learning to screen, quantify, and characterize suspected microplastics and living microorganisms (bacteria, cocci, microalgae, yeast) from optical micrographs.
          </p>

          {/* Action CTAs */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              alignItems: 'center',
              gap: '14px',
              marginBottom: '56px',
            }}
          >
            <button
              onClick={onOpenLab}
              className="btn-emerald"
              style={{
                padding: '12px 28px',
                fontSize: '13px',
                fontWeight: 600,
                letterSpacing: '0.04em',
              }}
            >
              <span>LAUNCH AI LAB</span>
              <span style={{ fontSize: '14px' }}>→</span>
            </button>

            <button
              onClick={handleDiscoverScience}
              className="btn-lab-outline"
              style={{
                padding: '11px 24px',
                fontSize: '13px',
                fontWeight: 600,
                letterSpacing: '0.04em',
              }}
            >
              <span>EXPLORE THE SCIENCE</span>
              <span style={{ fontSize: '13px' }}>↓</span>
            </button>
          </div>

          {/* Genuine Product Capabilities */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '16px',
              paddingTop: '28px',
              borderTop: '1px solid #E5E9E4',
            }}
          >
            <div
              style={{
                backgroundColor: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '14px 16px',
                boxShadow: '0 1px 3px rgba(25, 45, 35, 0.04)',
              }}
            >
              <div
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '10px',
                  letterSpacing: '0.08em',
                  color: '#128A17',
                  fontWeight: 600,
                  marginBottom: '6px',
                }}
              >
                01 // OPTICS
              </div>
              <div
                style={{
                  fontFamily: "'Manrope', sans-serif",
                  fontSize: '13px',
                  fontWeight: 700,
                  color: '#18211F',
                  lineHeight: 1.4,
                }}
              >
                Microscopic Image Analysis
              </div>
            </div>

            <div
              style={{
                backgroundColor: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '14px 16px',
                boxShadow: '0 1px 3px rgba(25, 45, 35, 0.04)',
              }}
            >
              <div
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '10px',
                  letterSpacing: '0.08em',
                  color: '#4779B8',
                  fontWeight: 600,
                  marginBottom: '6px',
                }}
              >
                02 // DETECTION
              </div>
              <div
                style={{
                  fontFamily: "'Manrope', sans-serif",
                  fontSize: '13px',
                  fontWeight: 700,
                  color: '#18211F',
                  lineHeight: 1.4,
                }}
              >
                AI Particle Localization
              </div>
            </div>

            <div
              style={{
                backgroundColor: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '14px 16px',
                boxShadow: '0 1px 3px rgba(25, 45, 35, 0.04)',
              }}
            >
              <div
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '10px',
                  letterSpacing: '0.08em',
                  color: '#128A17',
                  fontWeight: 600,
                  marginBottom: '6px',
                }}
              >
                03 // METROLOGY
              </div>
              <div
                style={{
                  fontFamily: "'Manrope', sans-serif",
                  fontSize: '13px',
                  fontWeight: 700,
                  color: '#18211F',
                  lineHeight: 1.4,
                }}
              >
                Calibrated Particle Sizing
              </div>
            </div>
          </div>

        </div>
      </div>

      {/* Floating 3D Interaction Indicator (Bottom Right) */}
      <div
        style={{
          position: 'absolute',
          bottom: '24px',
          right: '36px',
          zIndex: 10,
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: '10px',
          letterSpacing: '0.06em',
          color: '#78827D',
          backgroundColor: 'rgba(255, 255, 255, 0.85)',
          backdropFilter: 'blur(8px)',
          padding: '6px 14px',
          borderRadius: '20px',
          border: '1px solid #E5E9E4',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          pointerEvents: 'none',
          boxShadow: '0 1px 4px rgba(25, 45, 35, 0.04)',
        }}
      >
        <span
          style={{
            width: '6px',
            height: '6px',
            backgroundColor: '#20F329',
            borderRadius: '50%',
          }}
        />
        <span>Interactive 3D Stage // Move cursor to rotate &amp; examine</span>
      </div>
    </section>
  );
}
