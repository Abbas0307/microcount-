import React from "react";

/* ─────────────────────────────────────────────
   SectionScience — 01 THE SCIENCE
   MicroCount AI · Premium Scientific Laboratory Software
   Calm, spacious, high-contrast scientific typography
───────────────────────────────────────────── */

/* ── Microplastic SVG Visualization ── */
function MicroplasticViz() {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "28px",
        padding: "20px 24px",
        backgroundColor: "#FFFFFF",
        border: "1px solid #E5E9E4",
        borderRadius: "8px",
        boxShadow: "0 1px 3px rgba(25, 45, 35, 0.04)",
      }}
    >
      {/* Fibre — thin elongated capsule */}
      <div style={{ display: "flex", alignItems: "center", gap: "20px" }}>
        <svg width="120" height="28" viewBox="0 0 120 28" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="1" y="9" width="118" height="10" rx="5" stroke="#167D63" strokeWidth="1.5" fill="rgba(22, 125, 99, 0.06)" />
          <ellipse cx="14" cy="14" rx="13" ry="5" fill="none" stroke="#167D63" strokeWidth="1.5" />
          <ellipse cx="106" cy="14" rx="13" ry="5" fill="none" stroke="#167D63" strokeWidth="1.5" />
        </svg>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: "11px",
            color: "#18211F",
            fontWeight: 600,
            letterSpacing: "0.06em",
          }}
        >
          Fibre
        </span>
      </div>

      {/* Fragment — irregular polygon */}
      <div style={{ display: "flex", alignItems: "center", gap: "20px" }}>
        <svg width="68" height="58" viewBox="0 0 68 58" fill="none" xmlns="http://www.w3.org/2000/svg">
          <polygon
            points="34,4 60,16 62,44 42,54 12,50 6,22"
            fill="rgba(71, 121, 184, 0.12)"
            stroke="#4779B8"
            strokeWidth="1.5"
            strokeLinejoin="round"
          />
        </svg>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: "11px",
            color: "#18211F",
            fontWeight: 600,
            letterSpacing: "0.06em",
          }}
        >
          Fragment
        </span>
      </div>

      {/* Film — thin wide rectangle */}
      <div style={{ display: "flex", alignItems: "center", gap: "20px" }}>
        <svg width="110" height="38" viewBox="0 0 110 38" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect
            x="1"
            y="8"
            width="108"
            height="22"
            rx="2"
            fill="rgba(214, 154, 54, 0.08)"
            stroke="#D69A36"
            strokeWidth="1.2"
          />
          <line x1="18" y1="15" x2="92" y2="15" stroke="rgba(214, 154, 54, 0.3)" strokeWidth="0.8" />
          <line x1="18" y1="22" x2="92" y2="22" stroke="rgba(214, 154, 54, 0.3)" strokeWidth="0.8" />
        </svg>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: "11px",
            color: "#18211F",
            fontWeight: 600,
            letterSpacing: "0.06em",
          }}
        >
          Film
        </span>
      </div>

      {/* Pellet / Bead — circle */}
      <div style={{ display: "flex", alignItems: "center", gap: "20px" }}>
        <svg width="68" height="38" viewBox="0 0 68 38" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="19" cy="19" r="16" fill="rgba(39, 132, 95, 0.15)" />
          <circle cx="19" cy="19" r="16" stroke="#27845F" strokeWidth="1.5" />
          <ellipse cx="14" cy="14" rx="5" ry="3" fill="#27845F" fillOpacity="0.4" transform="rotate(-20 14 14)" />
        </svg>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: "11px",
            color: "#18211F",
            fontWeight: 600,
            letterSpacing: "0.06em",
          }}
        >
          Pellet / Bead
        </span>
      </div>
    </div>
  );
}

/* ── Stat item ── */
function StatFact({ value, label, color = "#167D63" }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
      <span
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: "clamp(28px, 3.5vw, 36px)",
          fontWeight: "700",
          color,
          letterSpacing: "-0.02em",
          lineHeight: 1,
        }}
      >
        {value}
      </span>
      <span
        style={{
          fontFamily: "'Inter', sans-serif",
          fontSize: "13px",
          color: "#57625E",
          lineHeight: 1.5,
          maxWidth: "160px",
        }}
      >
        {label}
      </span>
    </div>
  );
}

/* ── Source item ── */
function SourceItem({ number, title, description }) {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "12px",
        backgroundColor: "#FFFFFF",
        padding: "24px",
        borderRadius: "8px",
        border: "1px solid #E5E9E4",
        boxShadow: "0 1px 3px rgba(25, 45, 35, 0.03)",
      }}
    >
      <span
        style={{
          fontFamily: "'Manrope', sans-serif",
          fontSize: "36px",
          fontWeight: "800",
          color: "rgba(22, 125, 99, 0.25)",
          lineHeight: 1,
          letterSpacing: "-0.03em",
        }}
      >
        {number}
      </span>
      <span
        style={{
          fontFamily: "'Manrope', sans-serif",
          fontSize: "16px",
          fontWeight: "700",
          color: "#18211F",
          lineHeight: 1.3,
        }}
      >
        {title}
      </span>
      <span
        style={{
          fontFamily: "'Inter', sans-serif",
          fontSize: "13px",
          color: "#57625E",
          lineHeight: 1.65,
        }}
      >
        {description}
      </span>
    </div>
  );
}

/* ── Data stat for quote block ── */
function QuoteStat({ value, label }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
      <span
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: "clamp(24px, 2.5vw, 32px)",
          fontWeight: "700",
          color: "#128A17",
          letterSpacing: "-0.02em",
          lineHeight: 1,
        }}
      >
        {value}
      </span>
      <span
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: "11px",
          color: "#57625E",
          letterSpacing: "0.04em",
          lineHeight: 1.5,
          maxWidth: "160px",
        }}
      >
        {label}
      </span>
    </div>
  );
}

/* ═══════════════════════════════════════
   MAIN COMPONENT
═══════════════════════════════════════ */
export default function SectionScience() {
  return (
    <section
      id="science"
      style={{
        backgroundColor: "#FFFFFF",
        paddingTop: "120px",
        paddingBottom: "120px",
        overflowX: "hidden",
        position: "relative",
        borderTop: "1px solid #E5E9E4",
      }}
    >
      <div
        style={{
          maxWidth: "1240px",
          margin: "0 auto",
          paddingLeft: "clamp(24px, 5vw, 64px)",
          paddingRight: "clamp(24px, 5vw, 64px)",
        }}
      >

        {/* ── BLOCK 1 — INTRO HEADING ── */}
        <div style={{ marginBottom: "80px" }}>
          <p
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: "11px",
              color: "#128A17",
              fontWeight: 600,
              letterSpacing: "0.12em",
              textTransform: "uppercase",
              marginBottom: "16px",
              marginTop: 0,
            }}
          >
            01 — THE SCIENCE
          </p>

          <h2
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontWeight: "800",
              fontSize: "clamp(36px, 5vw, 56px)",
              color: "#18211F",
              letterSpacing: "-0.03em",
              lineHeight: 1.1,
              margin: "0 0 24px 0",
            }}
          >
            Understanding the invisible.
          </h2>

          <p
            style={{
              fontFamily: "'Inter', 'Manrope', sans-serif",
              fontWeight: "400",
              fontSize: "16px",
              color: "#57625E",
              maxWidth: "600px",
              lineHeight: 1.7,
              margin: 0,
            }}
          >
            Every year, millions of tonnes of plastic enter the world&apos;s
            aquatic systems, breaking down into microscopic fragments undetectable
            by human eye. Automated optical microscopy provides scalable screening.
          </p>
        </div>

        {/* ── BLOCK 2 — WHAT ARE MICROPLASTICS ── */}
        <div
          style={{
            display: "flex",
            gap: "clamp(32px, 5vw, 64px)",
            alignItems: "flex-start",
            marginBottom: "96px",
            flexWrap: "wrap",
          }}
        >
          {/* LEFT — text */}
          <div style={{ flex: "1 1 52%", minWidth: "280px" }}>
            <h3
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontWeight: "700",
                fontSize: "24px",
                color: "#18211F",
                letterSpacing: "-0.02em",
                lineHeight: 1.3,
                margin: "0 0 16px 0",
              }}
            >
              What are microplastics?
            </h3>

            <p
              style={{
                fontFamily: "'Inter', sans-serif",
                fontWeight: "400",
                fontSize: "15px",
                color: "#57625E",
                lineHeight: 1.75,
                margin: "0 0 20px 0",
              }}
            >
              Microplastics are defined as polymer particles smaller than{" "}
              <strong style={{ color: "#18211F", fontWeight: "600" }}>5 mm</strong>{" "}
              in their longest dimension. In academic and regulatory frameworks, they are classified into:
            </p>

            {/* Classification blocks */}
            <div
              style={{
                borderLeft: "3px solid #167D63",
                paddingLeft: "16px",
                marginBottom: "14px",
                background: 'transparent',
                padding: "12px 16px",
                borderRadius: "0 6px 6px 0",
              }}
            >
              <p
                style={{
                  fontFamily: "'Inter', sans-serif",
                  fontSize: "14px",
                  color: "#57625E",
                  lineHeight: 1.6,
                  margin: 0,
                }}
              >
                <strong
                  style={{
                    color: "#128A17",
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    letterSpacing: "0.06em",
                  }}
                >
                  PRIMARY
                </strong>{" "}
                microplastics — engineered at microscopic scale (pre-production nurdles, cosmetic microbeads, synthetic textile fibres).
              </p>
            </div>

            <div
              style={{
                borderLeft: "3px solid #4779B8",
                paddingLeft: "16px",
                marginBottom: "36px",
                background: 'transparent',
                padding: "12px 16px",
                borderRadius: "0 6px 6px 0",
              }}
            >
              <p
                style={{
                  fontFamily: "'Inter', sans-serif",
                  fontSize: "14px",
                  color: "#57625E",
                  lineHeight: 1.6,
                  margin: 0,
                }}
              >
                <strong
                  style={{
                    color: "#4779B8",
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    letterSpacing: "0.06em",
                  }}
                >
                  SECONDARY
                </strong>{" "}
                microplastics — formed from environmental weathering, UV photodegradation, and mechanical fragmentation of macroplastics.
              </p>
            </div>

            {/* Stat facts */}
            <div style={{ display: "flex", gap: "48px" }}>
              <StatFact
                value="< 5 mm"
                label="Maximum dimension classification"
                color="#128A17"
              />
              <StatFact
                value="14M+ t"
                label="Annual marine particle accumulation"
                color="#4779B8"
              />
            </div>
          </div>

          {/* RIGHT — SVG visualization */}
          <div
            style={{
              flex: "1 1 40%",
              minWidth: "260px",
            }}
          >
            <p
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: "11px",
                color: "#78827D",
                letterSpacing: "0.08em",
                textTransform: "uppercase",
                marginBottom: "16px",
                marginTop: 0,
              }}
            >
              Particle Morphology Taxonomy
            </p>
            <MicroplasticViz />
          </div>
        </div>

        {/* ── BLOCK 3 — ENVIRONMENTAL SOURCES ── */}
        <div style={{ marginBottom: "0" }}>
          <h3
            style={{
              fontFamily: "'Manrope', sans-serif",
              fontWeight: "700",
              fontSize: "22px",
              color: "#18211F",
              letterSpacing: "-0.01em",
              margin: "0 0 32px 0",
            }}
          >
            Primary sources of aquatic contamination
          </h3>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
              gap: "20px",
            }}
          >
            <SourceItem
              number="01"
              title="Synthetic Textiles"
              description="Standard laundry washing releases up to 700,000 synthetic fibres per load. Polyester, nylon, and acrylic escape municipal filtration into waterways."
            />
            <SourceItem
              number="02"
              title="Cosmetics & Personal Care"
              description="Microbeads in industrial abrasives and personal care products enter drainage systems directly without settling in typical sedimentation basins."
            />
            <SourceItem
              number="03"
              title="Industrial Pre-Production"
              description="Resin pellets (nurdles) spilled during transport and manufacturing accumulate in freshwater rivers and coastal shorelines."
            />
            <SourceItem
              number="04"
              title="Photochemical Breakdown"
              description="UV exposure, waves, and mechanical grinding fracture macroplastics into increasingly fine, high surface-area secondary particles."
            />
          </div>
        </div>
      </div>

      {/* ── BLOCK 4 — WHY IT MATTERS ── */}
      <div
        style={{
          backgroundColor: "#EEF1EC",
          marginTop: "96px",
          padding: "clamp(56px, 6vw, 80px) clamp(24px, 5vw, 64px)",
          borderTop: "1px solid #E5E9E4",
          borderBottom: "1px solid #E5E9E4",
        }}
      >
        <div
          style={{
            maxWidth: "1240px",
            margin: "0 auto",
            display: "flex",
            gap: "clamp(36px, 5vw, 80px)",
            alignItems: "center",
            flexWrap: "wrap",
          }}
        >
          {/* LEFT — quote */}
          <div style={{ flex: "1 1 54%", minWidth: "280px" }}>
            <blockquote
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontWeight: "600",
                fontSize: "clamp(18px, 2.2vw, 26px)",
                color: "#18211F",
                lineHeight: 1.5,
                maxWidth: "680px",
                margin: 0,
                letterSpacing: "-0.01em",
              }}
            >
              “Microplastics have been detected in municipal tap water, marine biota, and human clinical specimens. Accurate quantification begins with reproducible particle identification.”
            </blockquote>
          </div>

          {/* RIGHT — Data display */}
          <div
            style={{
              flex: "0 1 auto",
              display: "flex",
              gap: "36px",
              flexWrap: "wrap",
            }}
          >
            <QuoteStat
              value="83%"
              label="Global tap water samples positive for microfibres"
            />
            <QuoteStat
              value="< 10 µm"
              label="Cellular translocation threshold"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
