import { useEffect, useRef } from "react";

const STEPS = [
  {
    number: "01",
    heading: "Sample Preparation",
    description:
      "Water samples are filtered through membrane substrates under clean conditions to isolate suspended particulate matter.",
  },
  {
    number: "02",
    heading: "Brightfield Imaging",
    description:
      "Specimens are photographed under calibrated optical microscopy to generate high-resolution single-field micrographs.",
  },
  {
    number: "03",
    heading: "Quality & Composite Check",
    description:
      "Automated inspection screens for multi-panel collages, illumination uniformity, and optical sharpness before inference.",
  },
  {
    number: "04",
    heading: "Preprocessing & Normalization",
    description:
      "Images are standardized and contrast-normalized to isolate faint translucent fragments from substrate textures.",
  },
  {
    number: "05",
    heading: "Deep Learning Localization",
    description:
      "Trained single-field object detection models predict bounding boxes and candidate particle morphology classes.",
  },
  {
    number: "06",
    heading: "Morphological Metrology",
    description:
      "Major length, minor width, projected area, and Feret dimensions are computed based on optical calibration scale.",
  },
  {
    number: "07",
    heading: "Human Review & Export",
    description:
      "Results undergo interactive inspection, classification adjustment, and export to CSV, annotated PNG, or COCO format.",
  },
];

export default function SectionWorkflow({ onOpenLab }) {
  const stepRefs = useRef([]);

  useEffect(() => {
    const observers = [];

    stepRefs.current.forEach((el) => {
      if (!el) return;
      const observer = new IntersectionObserver(
        ([entry]) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        },
        { threshold: 0.15 }
      );
      observer.observe(el);
      observers.push(observer);
    });

    return () => {
      observers.forEach((obs) => obs.disconnect());
    };
  }, []);

  return (
    <section
      id="how-it-works"
      style={{
        backgroundColor: "#FFFFFF",
        padding: "120px 0",
        position: "relative",
        borderTop: "1px solid #E5E9E4",
      }}
    >
      {/* Anchor alias for #workflow */}
      <div id="workflow" style={{ position: "absolute", top: "-56px" }} />
      <div
        style={{
          maxWidth: "1100px",
          margin: "0 auto",
          padding: "0 24px",
        }}
      >
        {/* ── Header ── */}
        <div style={{ marginBottom: "72px" }}>
          <span
            style={{
              display: "block",
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: "11px",
              letterSpacing: "0.12em",
              textTransform: "uppercase",
              color: "#128A17",
              fontWeight: 600,
              marginBottom: "16px",
            }}
          >
            03 — METHODOLOGY
          </span>
          <h2
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontWeight: 800,
              fontSize: "clamp(34px, 4.5vw, 52px)",
              lineHeight: 1.1,
              color: "#18211F",
              margin: 0,
              letterSpacing: "-0.02em",
            }}
          >
            Seven-step scientific workflow.
          </h2>
        </div>

        {/* ── Timeline ── */}
        <div
          style={{
            position: "relative",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          {/* Vertical spine */}
          <div
            style={{
              position: "absolute",
              top: "16px",
              bottom: "16px",
              left: "50%",
              transform: "translateX(-50%)",
              width: "2px",
              backgroundColor: "#E5E9E4",
              zIndex: 0,
            }}
          />

          {STEPS.map((step, index) => {
            const isRight = index % 2 === 0;

            return (
              <div
                key={step.number}
                ref={(el) => (stepRefs.current[index] = el)}
                style={{
                  position: "relative",
                  width: "100%",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: isRight ? "flex-end" : "flex-start",
                  marginBottom: "48px",
                  zIndex: 1,
                }}
              >
                {/* Center Node */}
                <div
                  style={{
                    position: "absolute",
                    left: "50%",
                    transform: "translateX(-50%)",
                    width: "14px",
                    height: "14px",
                    borderRadius: "50%",
                    backgroundColor: "#167D63",
                    boxShadow: "0 0 0 4px #E8F5F1",
                    zIndex: 2,
                  }}
                />

                {/* Content Box */}
                <div
                  style={{
                    width: "calc(50% - 40px)",
                    background: 'transparent',
                    border: "1px solid #E5E9E4",
                    borderRadius: "8px",
                    padding: "20px 24px",
                    boxShadow: "0 1px 3px rgba(25, 45, 35, 0.03)",
                  }}
                >
                  <span
                    style={{
                      display: "block",
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: "11px",
                      letterSpacing: "0.08em",
                      color: "#128A17",
                      fontWeight: 700,
                      marginBottom: "6px",
                    }}
                  >
                    STEP {step.number}
                  </span>
                  <h3
                    style={{
                      fontFamily: "'Manrope', sans-serif",
                      fontWeight: 700,
                      fontSize: "18px",
                      color: "#18211F",
                      margin: "0 0 8px 0",
                      lineHeight: 1.3,
                    }}
                  >
                    {step.heading}
                  </h3>
                  <p
                    style={{
                      fontFamily: "'Inter', sans-serif",
                      fontWeight: 400,
                      fontSize: "13px",
                      lineHeight: 1.6,
                      color: "#57625E",
                      margin: 0,
                    }}
                  >
                    {step.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        {/* ── Bottom CTA ── */}
        <div
          style={{
            marginTop: "64px",
            textAlign: "center",
          }}
        >
          <p
            style={{
              fontFamily: "'Manrope', sans-serif",
              fontWeight: 600,
              fontSize: "20px",
              color: "#18211F",
              margin: "0 0 24px 0",
            }}
          >
            Ready to analyze microscopy samples?
          </p>
          <button
            className="btn-emerald"
            onClick={onOpenLab}
            style={{
              padding: "12px 28px",
              fontSize: "13px",
              fontWeight: 600,
              letterSpacing: "0.06em",
              fontFamily: "'IBM Plex Mono', monospace",
            }}
          >
            <span>OPEN AI LAB</span>
            <span style={{ fontSize: "14px" }}>→</span>
          </button>
        </div>
      </div>
    </section>
  );
}
