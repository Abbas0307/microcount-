/**
 * MICROCOUNT AI — Liquid Glass Design System
 * Exact Accent: #20F329
 * 
 * Provides centralized style definitions for genuine Liquid Glass interfaces:
 * - Multi-stop translucent backgrounds with background blur
 * - Specular refraction bevels via inset highlights
 * - Soft ambient shadows with subtle neon glow
 * - High-contrast readable typography
 */

export const LIQUID_ACCENT = '#20F329';
export const LIQUID_ACCENT_HOVER = '#38FF41';
export const LIQUID_ACCENT_TEXT = '#07170A';
export const LIQUID_TEXT_PRIMARY = '#0F1914';
export const LIQUID_TEXT_SECONDARY = '#5E6B65';
export const LIQUID_TEXT_GREEN = '#128A17';

export const liquidGlass = {
  // Main Floating Card / Panel
  card: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.84) 0%, rgba(255, 255, 255, 0.65) 100%)',
    backdropFilter: 'blur(18px) saturate(160%)',
    WebkitBackdropFilter: 'blur(18px) saturate(160%)',
    border: '1px solid rgba(255, 255, 255, 0.85)',
    boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95), inset 0 0 0 1px rgba(255, 255, 255, 0.2)',
    borderRadius: '14px',
    transition: 'all 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
  },

  // Interactive Card with Hover Depth
  cardInteractive: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
    backdropFilter: 'blur(18px) saturate(160%)',
    WebkitBackdropFilter: 'blur(18px) saturate(160%)',
    border: '1px solid rgba(255, 255, 255, 0.85)',
    boxShadow: '0 8px 24px 0 rgba(10, 30, 15, 0.04), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
    borderRadius: '14px',
    transition: 'all 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
  },

  // Floating Island Toolbar (e.g. Canvas Overlays)
  toolbar: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.90) 0%, rgba(255, 255, 255, 0.72) 100%)',
    backdropFilter: 'blur(20px) saturate(180%)',
    WebkitBackdropFilter: 'blur(20px) saturate(180%)',
    border: '1px solid rgba(255, 255, 255, 0.95)',
    boxShadow: '0 12px 36px 0 rgba(10, 30, 15, 0.09), inset 0 1px 2px 0 rgba(255, 255, 255, 1), 0 1px 3px 0 rgba(32, 243, 41, 0.12)',
    borderRadius: '40px',
  },

  // Inner Wells, Stat Cards & Table Rows
  well: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.60) 0%, rgba(240, 246, 240, 0.45) 100%)',
    backdropFilter: 'blur(12px)',
    WebkitBackdropFilter: 'blur(12px)',
    border: '1px solid rgba(255, 255, 255, 0.75)',
    boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)',
    borderRadius: '10px',
  },

  // Primary Button with Exact #20F329 Glow
  btnPrimary: {
    background: 'linear-gradient(135deg, #20F329 0%, #17DE20 100%)',
    color: '#07170A',
    fontWeight: 700,
    fontFamily: "'Manrope', sans-serif",
    fontSize: '12px',
    letterSpacing: '0.04em',
    padding: '8px 18px',
    borderRadius: '8px',
    border: '1px solid rgba(255, 255, 255, 0.7)',
    boxShadow: '0 4px 16px rgba(32, 243, 41, 0.38), inset 0 1px 1px rgba(255, 255, 255, 0.85)',
    cursor: 'pointer',
    display: 'inline-flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '8px',
    transition: 'all 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
  },

  // Secondary Glass Outline Button
  btnSecondary: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.80) 0%, rgba(255, 255, 255, 0.55) 100%)',
    backdropFilter: 'blur(12px)',
    WebkitBackdropFilter: 'blur(12px)',
    color: '#0F1914',
    fontWeight: 600,
    fontFamily: "'Manrope', sans-serif",
    fontSize: '12px',
    padding: '7px 16px',
    borderRadius: '8px',
    border: '1px solid rgba(255, 255, 255, 0.85)',
    boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
    cursor: 'pointer',
    display: 'inline-flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '6px',
    transition: 'all 0.2s ease',
  },

  // Glass Inputs and Selects
  input: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(245, 248, 245, 0.65) 100%)',
    backdropFilter: 'blur(12px)',
    WebkitBackdropFilter: 'blur(12px)',
    border: '1px solid rgba(255, 255, 255, 0.85)',
    borderRadius: '8px',
    padding: '7px 12px',
    fontSize: '12px',
    fontWeight: 600,
    color: '#0F1914',
    outline: 'none',
    boxShadow: 'inset 0 1px 2px rgba(10, 30, 15, 0.03), 0 1px 3px rgba(255, 255, 255, 0.8)',
    transition: 'border-color 0.2s, box-shadow 0.2s',
  },

  // Active / Highlight Badge with #20F329 Glow
  badgeAccent: {
    background: 'rgba(32, 243, 41, 0.14)',
    border: '1px solid rgba(32, 243, 41, 0.40)',
    color: '#0F7414',
    boxShadow: '0 0 12px rgba(32, 243, 41, 0.22), inset 0 1px 1px rgba(255, 255, 255, 0.6)',
    borderRadius: '20px',
    padding: '3px 10px',
    fontSize: '11px',
    fontWeight: 700,
    display: 'inline-flex',
    alignItems: 'center',
    gap: '6px',
  },

  // Glass Modal Window
  modal: {
    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.92) 0%, rgba(248, 252, 249, 0.86) 100%)',
    backdropFilter: 'blur(24px) saturate(180%)',
    WebkitBackdropFilter: 'blur(24px) saturate(180%)',
    border: '1px solid rgba(255, 255, 255, 0.95)',
    boxShadow: '0 24px 64px rgba(10, 30, 15, 0.14), inset 0 1px 2px rgba(255, 255, 255, 1)',
    borderRadius: '16px',
  }
};
