import { useState } from "react";

/* ─── Specimen Data ─────────────────────────────────────────── */
const SPECIMENS = [
  {
    id: 0,
    code: "TYPE-01",
    title: "FIBRES",
    classification: "Linear / Filamentous",
    description:
      "Elongated thread-like particles shed primarily during the washing of synthetic fabrics. Each laundry cycle can release over 700,000 fibres into wastewater systems, most of which pass through filtration undetected.",
    sizeRange: "0.1 – 5 mm",
    source: "Textile washing, tire wear",
    accent: "#167D63",
    span: "fibre",
    svg: (
      <svg
        viewBox="0 0 200 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Fibre SVG diagram"
      >
        <path
          d="M10 60 C30 30, 50 90, 70 60 C90 30, 110 90, 130 60 C150 30, 170 90, 190 60"
          stroke="#167D63"
          strokeWidth="2.5"
          strokeLinecap="round"
          fill="none"
        />
        <path
          d="M10 80 C30 55, 50 105, 70 80 C90 55, 110 105, 130 80 C150 55, 170 105, 190 80"
          stroke="#167D63"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeOpacity="0.5"
          fill="none"
        />
        <path
          d="M20 40 C45 20, 65 65, 90 40 C115 15, 140 65, 165 40"
          stroke="#167D63"
          strokeWidth="1"
          strokeLinecap="round"
          strokeOpacity="0.3"
          fill="none"
        />
        {[40, 80, 120, 160].map((x) => (
          <line
            key={x}
            x1={x}
            y1={55}
            x2={x}
            y2={65}
            stroke="#167D63"
            strokeWidth="0.8"
            strokeOpacity="0.5"
          />
        ))}
      </svg>
    ),
  },
  {
    id: 1,
    code: "TYPE-02",
    title: "FRAGMENTS",
    classification: "Irregular / Angular",
    description:
      "Irregular angular shards produced through mechanical and photo-oxidative degradation of larger plastic items. Their sharp edges allow them to lodge in the digestive tracts of marine organisms, causing physical damage.",
    sizeRange: "0.1 – 4 mm",
    source: "Bottle caps, packaging breakdown",
    accent: "#4779B8",
    span: "fragment",
    svg: (
      <svg
        viewBox="0 0 160 160"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Fragment SVG diagram"
      >
        <polygon
          points="80,18 138,52 148,110 100,148 42,138 14,88 28,38"
          fill="#4779B8"
          fillOpacity="0.12"
          stroke="#4779B8"
          strokeWidth="1.5"
        />
        <line x1="80" y1="18" x2="100" y2="148" stroke="#4779B8" strokeWidth="0.8" strokeOpacity="0.4" />
        <line x1="14" y1="88" x2="148" y2="110" stroke="#4779B8" strokeWidth="0.8" strokeOpacity="0.4" />
        <line x1="28" y1="38" x2="138" y2="52" stroke="#4779B8" strokeWidth="0.6" strokeOpacity="0.3" />
        <polygon
          points="110,25 135,40 125,65 95,55"
          fill="#4779B8"
          fillOpacity="0.18"
          stroke="#4779B8"
          strokeWidth="1"
        />
        <circle cx="80" cy="80" r="1.5" fill="#4779B8" fillOpacity="0.6" />
        <circle cx="100" cy="100" r="1" fill="#4779B8" fillOpacity="0.4" />
      </svg>
    ),
  },
  {
    id: 2,
    code: "TYPE-03",
    title: "FILMS",
    classification: "Planar / Sheet-like",
    description:
      "Thin semi-transparent sheet particles derived from plastic bags and multilayer packaging. Films have an extremely high surface area-to-mass ratio, enabling them to adsorb persistent organic pollutants from the surrounding water column.",
    sizeRange: "0.5 – 5 mm",
    source: "Plastic bags, packaging films",
    accent: "#D69A36",
    span: "film",
    svg: (
      <svg
        viewBox="0 0 200 130"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Film SVG diagram"
      >
        <path
          d="M20 20 L180 20 L180 85 C165 95, 145 75, 125 85 C105 95, 85 75, 65 85 C45 95, 25 75, 20 85 Z"
          fill="#D69A36"
          fillOpacity="0.08"
          stroke="#D69A36"
          strokeWidth="1.2"
        />
        {[35, 50, 65].map((y) => (
          <line
            key={y}
            x1="30"
            y1={y}
            x2="170"
            y2={y}
            stroke="#D69A36"
            strokeWidth="0.6"
            strokeOpacity="0.3"
          />
        ))}
        <line x1="20" y1="20" x2="180" y2="20" stroke="#D69A36" strokeWidth="1.5" strokeOpacity="0.8" />
      </svg>
    ),
  },
  {
    id: 3,
    code: "TYPE-04",
    title: "BEADS & PELLETS",
    classification: "Spherical / Nurdles",
    description:
      "Manufactured spherical particles used in cosmetics or as pre-production resin pellets (nurdles). Their uniform shape and buoyancy allow them to travel vast oceanic distances, acting as vectors for hydrophobic chemical pollutants.",
    sizeRange: "1 – 5 mm",
    source: "Cosmetics, pre-production pellets",
    accent: "#27845F",
    span: "bead",
    svg: (
      <svg
        viewBox="0 0 220 100"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Beads and Pellets SVG diagram"
      >
        <circle cx="110" cy="50" r="32" fill="#27845F" fillOpacity="0.10" stroke="#27845F" strokeWidth="1.5" />
        <circle cx="110" cy="50" r="22" fill="#27845F" fillOpacity="0.06" stroke="#27845F" strokeWidth="0.8" strokeDasharray="4 3" />
        <circle cx="99" cy="40" r="5" fill="#27845F" fillOpacity="0.25" />
        <circle cx="52" cy="58" r="18" fill="#27845F" fillOpacity="0.08" stroke="#27845F" strokeWidth="1" />
        <circle cx="168" cy="52" r="14" fill="#27845F" fillOpacity="0.08" stroke="#27845F" strokeWidth="1" />
      </svg>
    ),
  },
  {
    id: 4,
    code: "BIO-01",
    title: "BACILLI (ROD BACTERIA)",
    classification: "Living Organism / Rod-Shaped",
    description:
      "Elongated cylindrical prokaryotic cells such as E. coli or Lactobacillus. Unlike synthetic plastic fibres, bacilli exhibit high membrane fluidity, regular aspect ratios (2.0 - 4.5x), and distinct cellular poles under high-power optical magnification.",
    sizeRange: "0.5 – 5 µm",
    source: "Bacterial cultures, soil, water biofilms",
    accent: "#10B981",
    span: "bacillus",
    svg: (
      <svg
        viewBox="0 0 200 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Bacilli rod bacteria diagram"
      >
        <rect x="25" y="45" width="70" height="24" rx="12" fill="#10B981" fillOpacity="0.18" stroke="#10B981" strokeWidth="2" />
        <ellipse cx="60" cy="57" rx="22" ry="4" fill="#10B981" fillOpacity="0.3" />
        <rect x="110" y="30" width="65" height="22" rx="11" transform="rotate(25 110 30)" fill="#10B981" fillOpacity="0.18" stroke="#10B981" strokeWidth="2" />
        <circle cx="165" cy="85" r="4" fill="#10B981" fillOpacity="0.4" />
        <circle cx="45" cy="25" r="3" fill="#10B981" fillOpacity="0.4" />
      </svg>
    ),
  },
  {
    id: 5,
    code: "BIO-02",
    title: "COCCI & CLUSTERS",
    classification: "Living Organism / Spherical CFU",
    description:
      "Spherical bacteria (Staphylococcus, Micrococcus) forming grape-like clusters or tetrads. Distinguished from synthetic resin nurdles by their micron scale (0.5 - 1.5 µm), refractive lipid halos, and colony-forming unit (CFU) aggregate morphology.",
    sizeRange: "0.5 – 2 µm",
    source: "Clinical isolates, skin flora, aquatic microbialites",
    accent: "#8B5CF6",
    span: "coccus",
    svg: (
      <svg
        viewBox="0 0 200 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Cocci bacterial clusters diagram"
      >
        <circle cx="85" cy="55" r="14" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
        <circle cx="105" cy="45" r="13" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
        <circle cx="115" cy="65" r="14" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
        <circle cx="95" cy="75" r="12" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
        <circle cx="75" cy="70" r="11" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
        <circle cx="135" cy="50" r="10" fill="#8B5CF6" fillOpacity="0.25" stroke="#8B5CF6" strokeWidth="1.5" />
      </svg>
    ),
  },
  {
    id: 6,
    code: "BIO-03",
    title: "DIATOMS & MICROALGAE",
    classification: "Living Aquatic / Phytoplankton",
    description:
      "Photosynthetic unicellular eukaryotic microorganisms. Pennate diatoms secrete ornate silica frustules with bilateral symmetry, while green Chlorella microalgae exhibit spherical chloroplast geometries that autofluoresce.",
    sizeRange: "2 – 100 µm",
    source: "Freshwater lakes, ocean surface microlayer",
    accent: "#06B6D4",
    span: "diatom",
    svg: (
      <svg
        viewBox="0 0 200 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="Diatom and microalgae diagram"
      >
        <ellipse cx="100" cy="60" rx="65" ry="18" fill="#06B6D4" fillOpacity="0.15" stroke="#06B6D4" strokeWidth="2" />
        <line x1="45" y1="60" x2="155" y2="60" stroke="#06B6D4" strokeWidth="1.2" strokeDasharray="3 2" />
        <circle cx="100" cy="60" r="6" fill="#06B6D4" fillOpacity="0.4" />
        <circle cx="35" cy="30" r="12" fill="#10B981" fillOpacity="0.25" stroke="#10B981" strokeWidth="1.5" />
        <circle cx="165" cy="90" r="10" fill="#10B981" fillOpacity="0.25" stroke="#10B981" strokeWidth="1.5" />
      </svg>
    ),
  },
];

export default function SectionSpecimens() {
  const [active, setActive] = useState(0);
  const [hovered, setHovered] = useState(null);

  const effectiveActive = hovered !== null ? hovered : active;

  return (
    <section
      id="specimens"
      style={{
        background: "#F5F6F2",
        padding: "120px 0",
        fontFamily: "'Inter', 'Manrope', sans-serif",
        overflow: "hidden",
        borderTop: "1px solid #E5E9E4",
      }}
    >
      <div
        style={{
          maxWidth: 1240,
          margin: "0 auto",
          padding: "0 48px",
        }}
      >
        {/* ── Header ── */}
        <div style={{ maxWidth: 720, marginBottom: "56px" }}>
          <p
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: "11px",
              letterSpacing: "0.12em",
              color: "#128A17",
              fontWeight: 600,
              marginBottom: 16,
              textTransform: "uppercase",
            }}
          >
            02 — SPECIMEN TYPES
          </p>

          <h2
            style={{
              fontFamily: "'Plus Jakarta Sans', 'Manrope', 'Sora', sans-serif",
              fontWeight: 800,
              fontSize: "clamp(34px, 4.2vw, 52px)",
              lineHeight: 1.1,
              color: "#18211F",
              margin: "0 0 20px",
              letterSpacing: "-0.02em",
            }}
          >
            Synthetic Microplastics & Living Microorganisms.
          </h2>

          <p
            style={{
              fontFamily: "'Plus Jakarta Sans', 'Inter', sans-serif",
              fontWeight: 400,
              fontSize: 16,
              lineHeight: 1.65,
              color: "#57625E",
              maxWidth: 620,
              margin: 0,
            }}
          >
            Standardized geometric and biological classifications for environmental particles and living microbial cytology (bacteria, cocci, microalgae) observed under optical microscopy.
          </p>
        </div>

        {/* ── Cards Grid ── */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
            gap: "20px",
          }}
        >
          {SPECIMENS.map((spec) => {
            const isActive = effectiveActive === spec.id;

            return (
              <div
                key={spec.id}
                onClick={() => setActive(spec.id)}
                onMouseEnter={() => setHovered(spec.id)}
                onMouseLeave={() => setHovered(null)}
                role="button"
                tabIndex={0}
                aria-pressed={isActive}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") setActive(spec.id);
                }}
                style={{
                  backgroundColor: "#FFFFFF",
                  border: isActive ? `1.5px solid ${spec.accent}` : "1px solid #E5E9E4",
                  borderRadius: "8px",
                  padding: "28px 24px",
                  cursor: "pointer",
                  transition: "all 0.25s ease",
                  boxShadow: isActive
                    ? "0 8px 24px rgba(25, 45, 35, 0.08)"
                    : "0 1px 3px rgba(25, 45, 35, 0.03)",
                  display: "flex",
                  flexDirection: "column",
                }}
              >
                {/* SVG Visual */}
                <div
                  style={{
                    width: "100%",
                    height: "110px",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    marginBottom: 20,
                  }}
                >
                  {spec.svg}
                </div>

                {/* Code label */}
                <p
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: 10,
                    color: spec.accent,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    marginBottom: 6,
                  }}
                >
                  {spec.code} // {spec.classification}
                </p>

                {/* Title */}
                <h3
                  style={{
                    fontFamily: "'Manrope', sans-serif",
                    fontWeight: 700,
                    fontSize: 18,
                    color: "#18211F",
                    margin: "0 0 12px 0",
                  }}
                >
                  {spec.title}
                </h3>

                <p
                  style={{
                    fontFamily: "'Inter', sans-serif",
                    fontWeight: 400,
                    fontSize: 13,
                    lineHeight: 1.6,
                    color: "#57625E",
                    marginBottom: 20,
                    flex: 1,
                  }}
                >
                  {spec.description}
                </p>

                {/* Metadata Pills */}
                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    gap: 6,
                    paddingTop: 14,
                    borderTop: "1px solid #EEF1EC",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <span
                      style={{
                        width: 6,
                        height: 6,
                        borderRadius: "50%",
                        backgroundColor: spec.accent,
                      }}
                    />
                    <span
                      style={{
                        fontFamily: "'IBM Plex Mono', monospace",
                        fontSize: 10,
                        color: "#57625E",
                      }}
                    >
                      Size: {spec.sizeRange}
                    </span>
                  </div>

                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <span
                      style={{
                        width: 6,
                        height: 6,
                        borderRadius: "50%",
                        backgroundColor: "#A5ADA8",
                      }}
                    />
                    <span
                      style={{
                        fontFamily: "'IBM Plex Mono', monospace",
                        fontSize: 10,
                        color: "#78827D",
                      }}
                    >
                      Source: {spec.source}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* ── Bottom Factoid ── */}
        <div
          style={{
            marginTop: 64,
            padding: "20px 28px",
            backgroundColor: "#FFFFFF",
            border: "1px solid #E5E9E4",
            borderRadius: "8px",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "0 1px 3px rgba(25, 45, 35, 0.03)",
          }}
        >
          <p
            style={{
              fontFamily: "'Inter', sans-serif",
              fontWeight: 500,
              fontSize: 14,
              lineHeight: 1.6,
              color: "#57625E",
              margin: 0,
              textAlign: "center",
            }}
          >
            Fibres account for approximately{" "}
            <span style={{ color: "#128A17", fontWeight: 700 }}>35%</span> of all
            primary microplastic pollution in ocean environments, primarily from
            synthetic textile laundering.
          </p>
        </div>
      </div>
    </section>
  );
}
