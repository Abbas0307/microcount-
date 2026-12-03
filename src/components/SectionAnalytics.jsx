import React, { useState } from 'react';
import { Info } from 'lucide-react';

export default function SectionAnalytics() {
  const [selectedDataset, setSelectedDataset] = useState('sample-a');

  const datasets = {
    'sample-a': {
      title: 'Municipal Effluent Discharge (0.45µm Filter)',
      tag: 'BENCHMARK DATASET — SAMPLE MC-2026-0894X',
      totalParticles: 42,
      fibreCount: 24,
      fragmentCount: 11,
      filmCount: 5,
      pelletCount: 2,
      meanSize: '1.42 mm',
      distribution: [
        { bin: '< 0.1 mm', count: 6, pct: 14 },
        { bin: '0.1 – 0.5 mm', count: 18, pct: 43 },
        { bin: '0.5 – 1.0 mm', count: 12, pct: 29 },
        { bin: '1.0 – 5.0 mm', count: 6, pct: 14 },
      ],
      sampleMatrix: 'Wastewater Secondary Clarifier',
      filterVolume: '10.0 Litres',
      suspicionRate: '94.2% AI Confidence',
    },
    'sample-b': {
      title: 'Estuarine Surface Water (Manta Trawl 330µm)',
      tag: 'BENCHMARK DATASET — SAMPLE MC-2026-1142M',
      totalParticles: 19,
      fibreCount: 7,
      fragmentCount: 8,
      filmCount: 3,
      pelletCount: 1,
      meanSize: '2.10 mm',
      distribution: [
        { bin: '< 0.1 mm', count: 2, pct: 10 },
        { bin: '0.1 – 0.5 mm', count: 5, pct: 26 },
        { bin: '0.5 – 1.0 mm', count: 8, pct: 42 },
        { bin: '1.0 – 5.0 mm', count: 4, pct: 22 },
      ],
      sampleMatrix: 'Coastal Surface Waters',
      filterVolume: '500.0 Litres',
      suspicionRate: '96.8% AI Confidence',
    },
    'sample-c': {
      title: 'Laboratory Filtered Blank (Control Verification)',
      tag: 'BENCHMARK DATASET — CONTROL BLANK BLK-001',
      totalParticles: 1,
      fibreCount: 1,
      fragmentCount: 0,
      filmCount: 0,
      pelletCount: 0,
      meanSize: '0.85 mm',
      distribution: [
        { bin: '< 0.1 mm', count: 0, pct: 0 },
        { bin: '0.1 – 0.5 mm', count: 0, pct: 0 },
        { bin: '0.5 – 1.0 mm', count: 1, pct: 100 },
        { bin: '1.0 – 5.0 mm', count: 0, pct: 0 },
      ],
      sampleMatrix: 'Milli-Q Ultra-pure Deionised Water',
      filterVolume: '10.0 Litres',
      suspicionRate: '88.0% Airborne Fibre Artifact',
    },
  };

  const current = datasets[selectedDataset];

  return (
    <section
      id="analytics"
      style={{
        background: 'transparent',
        padding: '120px 0',
        position: 'relative',
        overflow: 'hidden',
        borderTop: '1px solid #E5E9E4',
      }}
    >
      <div style={{ maxWidth: '1240px', margin: '0 auto', padding: '0 48px' }}>
        
        {/* Section Header */}
        <div style={{ marginBottom: '56px' }}>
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
            04 — QUANTITATIVE ANALYTICS
          </div>

          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              alignItems: 'flex-end',
              justifyContent: 'space-between',
              gap: '24px',
            }}
          >
            <div>
              <h2
                style={{
                  fontFamily: "'Manrope', 'Sora', sans-serif",
                  fontSize: 'clamp(32px, 4vw, 48px)',
                  fontWeight: 800,
                  color: '#18211F',
                  lineHeight: 1.15,
                  letterSpacing: '-0.02em',
                  margin: '0 0 12px',
                }}
              >
                Particle enumeration &amp; distribution.
              </h2>
              <p
                style={{
                  fontFamily: "'Inter', sans-serif",
                  fontSize: '15px',
                  color: '#57625E',
                  maxWidth: '560px',
                  lineHeight: 1.65,
                  margin: 0,
                }}
              >
                Summary metrics across sample matrices. The workstation computes particle counts, classifies morphologies, and models size distributions.
              </p>
            </div>

            {/* Dataset Selector */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '11px',
                  color: '#57625E',
                  fontWeight: 600,
                  textTransform: 'uppercase',
                }}
              >
                Dataset:
              </span>
              <select
                value={selectedDataset}
                onChange={(e) => setSelectedDataset(e.target.value)}
                style={{
                  backgroundColor: '#FFFFFF',
                  color: '#18211F',
                  border: '1px solid #E5E9E4',
                  borderRadius: '6px',
                  padding: '8px 14px',
                  fontFamily: "'Inter', sans-serif",
                  fontSize: '12px',
                  fontWeight: 500,
                  outline: 'none',
                  cursor: 'pointer',
                  boxShadow: '0 1px 2px rgba(25, 45, 35, 0.04)',
                }}
              >
                <option value="sample-a">Effluent Discharge (Sample A)</option>
                <option value="sample-b">Surface Waters (Sample B)</option>
                <option value="sample-c">Filter Blank (Control)</option>
              </select>
            </div>
          </div>
        </div>

        {/* Dataset Notice Banner */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '12px 18px',
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            borderLeft: '4px solid #20F329',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
            borderRadius: '12px',
            marginBottom: '40px',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: '11px',
            flexWrap: 'wrap',
            gap: '12px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#128A17' }}>
            <Info size={15} />
            <span style={{ fontWeight: 600 }}>{current.tag}</span>
          </div>
          <div style={{ color: '#57625E' }}>
            Matrix: <strong style={{ color: '#18211F' }}>{current.sampleMatrix}</strong> &bull; Volume: <strong style={{ color: '#18211F' }}>{current.filterVolume}</strong>
          </div>
        </div>

        {/* Key Metrics Overview */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
            gap: '20px',
            marginBottom: '48px',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '24px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <div
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '10px',
                color: '#78827D',
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                marginBottom: '8px',
              }}
            >
              Total Candidates
            </div>
            <div
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '40px',
                fontWeight: 800,
                color: '#128A17',
                lineHeight: 1,
                marginBottom: '6px',
              }}
            >
              {current.totalParticles}
            </div>
            <div
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '12px',
                color: '#57625E',
              }}
            >
              Identified on filter membrane
            </div>
          </div>

          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '24px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <div
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '10px',
                color: '#78827D',
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                marginBottom: '8px',
              }}
            >
              Fibres
            </div>
            <div
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '40px',
                fontWeight: 800,
                color: '#18211F',
                lineHeight: 1,
                marginBottom: '6px',
              }}
            >
              {current.fibreCount}
            </div>
            <div
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '12px',
                color: '#57625E',
              }}
            >
              {Math.round((current.fibreCount / (current.totalParticles || 1)) * 100)}% of total count
            </div>
          </div>

          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '24px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <div
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '10px',
                color: '#78827D',
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                marginBottom: '8px',
              }}
            >
              Fragments
            </div>
            <div
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '40px',
                fontWeight: 800,
                color: '#4779B8',
                lineHeight: 1,
                marginBottom: '6px',
              }}
            >
              {current.fragmentCount}
            </div>
            <div
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '12px',
                color: '#57625E',
              }}
            >
              Angular degraded particles
            </div>
          </div>

          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '24px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <div
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '10px',
                color: '#78827D',
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                marginBottom: '8px',
              }}
            >
              Films &amp; Pellets
            </div>
            <div
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '40px',
                fontWeight: 800,
                color: '#D69A36',
                lineHeight: 1,
                marginBottom: '6px',
              }}
            >
              {current.filmCount + current.pelletCount}
            </div>
            <div
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '12px',
                color: '#57625E',
              }}
            >
              {current.filmCount} films &bull; {current.pelletCount} pellets
            </div>
          </div>
        </div>

        {/* Size Distribution & Category Breakdown */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '32px' }}>
          {/* Size Distribution */}
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '28px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <h3
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '17px',
                fontWeight: 700,
                color: '#18211F',
                marginBottom: '6px',
              }}
            >
              Particle Size Distribution (Feret Maximum)
            </h3>
            <p
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '13px',
                color: '#57625E',
                marginBottom: '24px',
              }}
            >
              Relative percentage of detected particles classified across standard size bins (&lt;5 mm).
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {current.distribution.map((item, idx) => (
                <div key={idx}>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#57625E',
                      marginBottom: '6px',
                    }}
                  >
                    <span>{item.bin}</span>
                    <span style={{ color: '#18211F', fontWeight: 600 }}>
                      {item.count} particles ({item.pct}%)
                    </span>
                  </div>
                  <div
                    style={{
                      width: '100%',
                      height: '6px',
                      background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.60) 0%, rgba(240, 246, 240, 0.45) 100%)', backdropFilter: 'blur(12px)',
                      borderRadius: '3px',
                      overflow: 'hidden',
                    }}
                  >
                    <div
                      style={{
                        height: '100%',
                        width: `${item.pct}%`,
                        backgroundColor: idx === 1 ? '#167D63' : idx === 2 ? '#4779B8' : '#27845F',
                        borderRadius: '3px',
                        transition: 'width 0.5s ease',
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Morphological Proportions */}
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '8px',
              padding: '28px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            }}
          >
            <h3
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontSize: '17px',
                fontWeight: 700,
                color: '#18211F',
                marginBottom: '6px',
              }}
            >
              Morphology Summary
            </h3>
            <p
              style={{
                fontFamily: "'Inter', sans-serif",
                fontSize: '13px',
                color: '#57625E',
                marginBottom: '24px',
              }}
            >
              Distribution of particle types identified on the substrate.
            </p>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: '16px',
              }}
            >
              <div
                style={{
                  padding: '16px',
                  background: 'transparent',
                  borderLeft: '3px solid #20F329',
                  borderRadius: '0 6px 6px 0',
                }}
              >
                <div style={{ color: '#78827D', fontSize: '10px', fontFamily: "'IBM Plex Mono', monospace", textTransform: 'uppercase' }}>Fibres</div>
                <div style={{ fontSize: '22px', fontWeight: 800, color: '#18211F', margin: '4px 0', fontFamily: "'Manrope', sans-serif" }}>
                  {current.fibreCount}
                </div>
                <div style={{ fontSize: '11px', color: '#128A17', fontWeight: 600, fontFamily: "'IBM Plex Mono', monospace" }}>
                  {Math.round((current.fibreCount / (current.totalParticles || 1)) * 100)}%
                </div>
              </div>

              <div
                style={{
                  padding: '16px',
                  background: 'transparent',
                  borderLeft: '3px solid #4779B8',
                  borderRadius: '0 6px 6px 0',
                }}
              >
                <div style={{ color: '#78827D', fontSize: '10px', fontFamily: "'IBM Plex Mono', monospace", textTransform: 'uppercase' }}>Fragments</div>
                <div style={{ fontSize: '22px', fontWeight: 800, color: '#18211F', margin: '4px 0', fontFamily: "'Manrope', sans-serif" }}>
                  {current.fragmentCount}
                </div>
                <div style={{ fontSize: '11px', color: '#4779B8', fontWeight: 600, fontFamily: "'IBM Plex Mono', monospace" }}>
                  {Math.round((current.fragmentCount / (current.totalParticles || 1)) * 100)}%
                </div>
              </div>

              <div
                style={{
                  padding: '16px',
                  background: 'transparent',
                  borderLeft: '3px solid #D69A36',
                  borderRadius: '0 6px 6px 0',
                }}
              >
                <div style={{ color: '#78827D', fontSize: '10px', fontFamily: "'IBM Plex Mono', monospace", textTransform: 'uppercase' }}>Films</div>
                <div style={{ fontSize: '22px', fontWeight: 800, color: '#18211F', margin: '4px 0', fontFamily: "'Manrope', sans-serif" }}>
                  {current.filmCount}
                </div>
                <div style={{ fontSize: '11px', color: '#D69A36', fontWeight: 600, fontFamily: "'IBM Plex Mono', monospace" }}>
                  {Math.round((current.filmCount / (current.totalParticles || 1)) * 100)}%
                </div>
              </div>

              <div
                style={{
                  padding: '16px',
                  background: 'transparent',
                  borderLeft: '3px solid #27845F',
                  borderRadius: '0 6px 6px 0',
                }}
              >
                <div style={{ color: '#78827D', fontSize: '10px', fontFamily: "'IBM Plex Mono', monospace", textTransform: 'uppercase' }}>Pellets</div>
                <div style={{ fontSize: '22px', fontWeight: 800, color: '#18211F', margin: '4px 0', fontFamily: "'Manrope', sans-serif" }}>
                  {current.pelletCount}
                </div>
                <div style={{ fontSize: '11px', color: '#27845F', fontWeight: 600, fontFamily: "'IBM Plex Mono', monospace" }}>
                  {Math.round((current.pelletCount / (current.totalParticles || 1)) * 100)}%
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>
    </section>
  );
}
