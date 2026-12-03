import React, { useState } from 'react';

const disciplines = [
  {
    id: 'biology',
    num: '01',
    label: 'ENVIRONMENTAL BIOLOGY',
    title: 'Biological Systems & Ecology',
    accent: '#167D63',
    description:
      'Investigating microplastic ingestion kinetics across aquatic organisms (zooplankton, bivalves, and fish), trophic transfer dynamics, and toxicological impacts on aquatic food webs.',
    icon: (
      <svg width="40" height="40" viewBox="0 0 48 48" fill="none">
        <circle cx="24" cy="24" r="15" stroke="#167D63" strokeWidth="1.5" />
        <circle cx="24" cy="24" r="7" stroke="#167D63" strokeWidth="1" strokeDasharray="3 2" />
        <circle cx="24" cy="18" r="2.5" fill="#167D63" />
        <path d="M16 30 Q24 18 32 30" stroke="#167D63" strokeWidth="1" strokeOpacity="0.4" fill="none" />
      </svg>
    ),
  },
  {
    id: 'engineering',
    num: '02',
    label: 'ENVIRONMENTAL ENGINEERING',
    title: 'Filtration & Sampling Metrology',
    accent: '#4779B8',
    description:
      'Standardizing environmental sampling protocols, fractional cascade filtration via stainless steel sieves and nitrocellulose membranes, ensuring representative particle concentration.',
    icon: (
      <svg width="40" height="40" viewBox="0 0 48 48" fill="none">
        <path d="M16 10 L32 10 L28 22 L34 22 L20 40 L24 26 L18 26 Z" stroke="#4779B8" strokeWidth="1.5" fill="none" strokeLinejoin="round" />
        <line x1="12" y1="16" x2="16" y2="16" stroke="#4779B8" strokeWidth="1" strokeOpacity="0.5" />
        <line x1="32" y1="16" x2="36" y2="16" stroke="#4779B8" strokeWidth="1" strokeOpacity="0.5" />
      </svg>
    ),
  },
  {
    id: 'vision',
    num: '03',
    label: 'COMPUTER VISION',
    title: 'Morphological Feature Segmentation',
    accent: '#27845F',
    description:
      'Applying optical spatial filtering, contrast normalization, and Feret caliper calculations to extract length, width, area, and aspect ratio from microscope imagery.',
    icon: (
      <svg width="40" height="40" viewBox="0 0 48 48" fill="none">
        <rect x="10" y="10" width="28" height="28" stroke="#27845F" strokeWidth="1.5" rx="3" />
        <circle cx="24" cy="24" r="6" stroke="#27845F" strokeWidth="1.5" />
        <line x1="6" y1="24" x2="10" y2="24" stroke="#27845F" strokeWidth="1.5" />
        <line x1="38" y1="24" x2="42" y2="24" stroke="#27845F" strokeWidth="1.5" />
      </svg>
    ),
  },
  {
    id: 'ai',
    num: '04',
    label: 'ARTIFICIAL INTELLIGENCE',
    title: 'Deep Learning Classification',
    accent: '#D69A36',
    description:
      'Leveraging neural networks trained on genuine brightfield microscopy datasets to identify suspected particles into fibres, fragments, films, and pellets.',
    icon: (
      <svg width="40" height="40" viewBox="0 0 48 48" fill="none">
        <circle cx="12" cy="18" r="3" fill="#D69A36" />
        <circle cx="12" cy="30" r="3" fill="#D69A36" />
        <circle cx="24" cy="14" r="3" fill="#4779B8" />
        <circle cx="24" cy="24" r="3.5" fill="#167D63" />
        <circle cx="24" cy="34" r="3" fill="#4779B8" />
        <circle cx="36" cy="24" r="3.5" fill="#D69A36" />
        <line x1="15" y1="18" x2="21" y2="14" stroke="#D69A36" strokeWidth="1" strokeOpacity="0.4" />
        <line x1="15" y1="30" x2="21" y2="24" stroke="#167D63" strokeWidth="1" strokeOpacity="0.4" />
        <line x1="27" y1="24" x2="33" y2="24" stroke="#D69A36" strokeWidth="1.2" />
      </svg>
    ),
  },
];

export default function SectionAbout() {
  const [hovered, setHovered] = useState(null);

  return (
    <section
      id="about"
      style={{
        backgroundColor: '#FFFFFF',
        padding: '120px 0',
        position: 'relative',
        overflow: 'hidden',
        borderTop: '1px solid #E5E9E4',
      }}
    >
      <div style={{ maxWidth: '1240px', margin: '0 auto', padding: '0 48px' }}>
        
        {/* Section Header */}
        <div style={{ marginBottom: '64px' }}>
          <div
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.12em',
              textTransform: 'uppercase',
              color: '#128A17',
              fontWeight: 600,
              marginBottom: '16px',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
            }}
          >
            <span style={{ width: '6px', height: '6px', backgroundColor: '#20F329', borderRadius: '50%' }} />
            05 — ABOUT THE PROJECT
          </div>

          <h2
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontSize: 'clamp(32px, 4vw, 48px)',
              fontWeight: 800,
              color: '#18211F',
              lineHeight: 1.15,
              letterSpacing: '-0.02em',
              margin: '0 0 16px',
            }}
          >
            Biology for engineers: an interdisciplinary initiative.
          </h2>

          <p
            style={{
              fontFamily: "'Inter', sans-serif",
              fontSize: '16px',
              color: '#57625E',
              maxWidth: '680px',
              lineHeight: 1.7,
              margin: 0,
            }}
          >
            MicroCount AI bridges environmental biology and software engineering. By pairing optical microscopy protocols with machine learning, the platform accelerates microplastic detection and provides reproducible particle measurements.
          </p>
        </div>

        {/* 4 Disciplines Grid */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
            gap: '24px',
            marginBottom: '64px',
          }}
        >
          {disciplines.map((d) => {
            const isHovered = hovered === d.id;
            return (
              <div
                key={d.id}
                onMouseEnter={() => setHovered(d.id)}
                onMouseLeave={() => setHovered(null)}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '14px',
                  background: 'transparent',
                  border: isHovered ? `1px solid ${d.accent}` : '1px solid #E5E9E4',
                  borderRadius: '8px',
                  padding: '28px 24px',
                  transition: 'all 0.25s ease',
                  boxShadow: isHovered ? '0 4px 16px rgba(25, 45, 35, 0.05)' : 'none',
                }}
              >
                <div>{d.icon}</div>

                <div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '10px',
                      color: d.accent,
                      fontWeight: 600,
                      letterSpacing: '0.08em',
                      textTransform: 'uppercase',
                      marginBottom: '4px',
                    }}
                  >
                    {d.num} // {d.label}
                  </div>
                  <h3
                    style={{
                      fontFamily: "'Manrope', sans-serif",
                      fontSize: '16px',
                      fontWeight: 700,
                      color: '#18211F',
                      margin: 0,
                    }}
                  >
                    {d.title}
                  </h3>
                </div>

                <p
                  style={{
                    fontFamily: "'Inter', sans-serif",
                    fontSize: '13px',
                    color: '#57625E',
                    lineHeight: 1.65,
                    margin: 0,
                  }}
                >
                  {d.description}
                </p>
              </div>
            );
          })}
        </div>

        {/* Project Statement Banner */}
        <div
          style={{
            padding: '28px 32px',
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.60) 0%, rgba(240, 246, 240, 0.45) 100%)', backdropFilter: 'blur(12px)',
            border: '1px solid #E5E9E4',
            borderLeft: '3px solid #20F329',
            borderRadius: '6px',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
          }}
        >
          <div
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '11px',
              color: '#128A17',
              fontWeight: 700,
              textTransform: 'uppercase',
              letterSpacing: '0.08em',
            }}
          >
            Project Scope &amp; Research Intent
          </div>
          <p
            style={{
              fontFamily: "'Inter', sans-serif",
              fontSize: '14px',
              color: '#18211F',
              lineHeight: 1.7,
              margin: 0,
            }}
          >
            “MicroCount AI operates as an accessible software suite that processes images captured using standard laboratory compound optical microscopes, enabling academic laboratories, educational institutions, and environmental monitoring programs to measure microplastic contamination rapidly and consistently.”
          </p>
        </div>

      </div>
    </section>
  );
}
