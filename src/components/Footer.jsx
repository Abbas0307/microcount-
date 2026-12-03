import React from "react";

const NAV_LINKS = ["Science", "Specimens", "AI Lab", "Analytics", "About"];

const TECH_ROWS = [
  { label: "Active Inference Model", value: "Candidate v3 (Laboratory Reference)" },
  { label: "Particle Morphologies", value: "Fibres, Fragments, Films, Pellets" },
  { label: "Quantification Modality", value: "Morphological Metrology, Single-Field" },
];

export default function Footer({ onOpenLab }) {
  return (
    <footer
      style={{
        backgroundColor: "#EEF1EC",
        borderTop: "1px solid #E5E9E4",
        fontFamily: "'Inter', 'Manrope', sans-serif",
      }}
    >
      {/* ── Large CTA Block ── */}
      <div
        style={{
          maxWidth: "1240px",
          margin: "0 auto",
          padding: "80px 48px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          flexWrap: "wrap",
          gap: "40px",
        }}
      >
        <div style={{ maxWidth: "600px" }}>
          <h2
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontWeight: 800,
              fontSize: "clamp(32px, 4vw, 44px)",
              lineHeight: 1.15,
              color: "#18211F",
              margin: "0 0 16px 0",
              letterSpacing: "-0.02em",
            }}
          >
            Analyze your samples now.
          </h2>
          <p
            style={{
              fontFamily: "'Inter', sans-serif",
              fontWeight: 400,
              fontSize: "15px",
              lineHeight: 1.65,
              color: "#57625E",
              margin: 0,
            }}
          >
            Upload a microscopic brightfield image and let the deep learning model screen, detect, and measure candidate microplastics with high precision.
          </p>
        </div>

        <div>
          <button
            onClick={onOpenLab}
            className="btn-emerald"
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontWeight: 600,
              fontSize: "13px",
              letterSpacing: "0.06em",
              padding: "14px 32px",
            }}
          >
            <span>START ANALYSIS</span>
            <span style={{ fontSize: "14px" }}>→</span>
          </button>
        </div>
      </div>

      {/* ── Info Columns ── */}
      <div
        style={{
          maxWidth: "1240px",
          margin: "0 auto",
          padding: "0 48px 60px",
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))",
          gap: "48px",
          alignItems: "start",
        }}
      >
        {/* Column 1 — Brand */}
        <div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "10px",
              marginBottom: "16px",
            }}
          >
            <div
              style={{
                width: "20px",
                height: "20px",
                border: "1.5px solid #167D63",
                borderRadius: "4px",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                backgroundColor: "rgba(32, 243, 41, 0.15)",
              }}
            >
              <div
                style={{
                  width: "6px",
                  height: "6px",
                  borderRadius: "50%",
                  backgroundColor: "#4779B8",
                }}
              />
            </div>
            <span
              style={{
                fontFamily: "'Manrope', sans-serif",
                fontWeight: 700,
                fontSize: "15px",
                letterSpacing: "-0.01em",
                color: "#18211F",
              }}
            >
              MICROCOUNT <span style={{ color: "#128A17" }}>AI</span>
            </span>
          </div>

          <p
            style={{
              fontFamily: "'Inter', sans-serif",
              fontWeight: 400,
              fontSize: "13px",
              lineHeight: 1.65,
              color: "#57625E",
              margin: 0,
            }}
          >
            An environmental microscopy analysis platform combining environmental biology, computer vision and machine learning for automated microplastic detection.
          </p>
        </div>

        {/* Column 2 — Navigation */}
        <nav>
          <p
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontWeight: 700,
              fontSize: "11px",
              letterSpacing: "0.10em",
              color: "#128A17",
              textTransform: "uppercase",
              margin: "0 0 16px 0",
            }}
          >
            Platform
          </p>
          <ul
            style={{
              listStyle: "none",
              margin: 0,
              padding: 0,
              display: "flex",
              flexDirection: "column",
              gap: "10px",
            }}
          >
            {NAV_LINKS.map((item) => (
              <li key={item}>
                <a
                  href={`#${item.toLowerCase().replace(/\s+/g, "-")}`}
                  style={{
                    fontFamily: "'Inter', sans-serif",
                    fontWeight: 500,
                    fontSize: "13px",
                    color: "#57625E",
                    textDecoration: "none",
                    transition: "color 0.15s ease",
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.color = "#167D63")}
                  onMouseLeave={(e) => (e.currentTarget.style.color = "#57625E")}
                >
                  {item}
                </a>
              </li>
            ))}
          </ul>
        </nav>

        {/* Column 3 — Technical System */}
        <div>
          <p
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontWeight: 700,
              fontSize: "11px",
              letterSpacing: "0.10em",
              color: "#128A17",
              textTransform: "uppercase",
              margin: "0 0 16px 0",
            }}
          >
            Specifications
          </p>
          <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
            {TECH_ROWS.map(({ label, value }) => (
              <div key={label}>
                <span
                  style={{
                    display: "block",
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: "10px",
                    letterSpacing: "0.06em",
                    color: "#78827D",
                    textTransform: "uppercase",
                    marginBottom: "2px",
                  }}
                >
                  {label}
                </span>
                <span
                  style={{
                    fontFamily: "'Inter', sans-serif",
                    fontWeight: 500,
                    fontSize: "13px",
                    color: "#18211F",
                  }}
                >
                  {value}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── Copyright Bar ── */}
      <div
        style={{
          borderTop: "1px solid #E5E9E4",
          background: 'transparent',
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "18px 48px",
          maxWidth: "100%",
          boxSizing: "border-box",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        <span
          style={{
            fontFamily: "'Inter', sans-serif",
            fontWeight: 400,
            fontSize: "12px",
            color: "#78827D",
          }}
        >
          © 2026 MicroCount AI. Developed for the Biology for Engineers Academic Program.
        </span>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: "11px",
            color: "#128A17",
            fontWeight: 600,
            letterSpacing: "0.06em",
          }}
        >
          v2.0.1 — ACADEMIC RELEASE FREEZE
        </span>
      </div>
    </footer>
  );
}
