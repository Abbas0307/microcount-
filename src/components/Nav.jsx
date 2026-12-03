import React, { useState, useEffect } from 'react';
import { Menu, X } from 'lucide-react';

const NAV_ITEMS = [
  { label: 'HOME', id: 'home' },
  { label: 'SCIENCE', id: 'science' },
  { label: 'SPECIMENS', id: 'specimens' },
  { label: 'HOW IT WORKS', id: 'how-it-works' },
  { label: 'AI LAB', id: 'ai-lab-section', isLab: true },
  { label: 'ANALYTICS', id: 'analytics' },
  { label: 'ABOUT', id: 'about' },
];

export default function Nav({ activeTab, setActiveTab, onOpenLab }) {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 15);
    };
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleItemClick = (item) => {
    setMobileOpen(false);
    window.location.hash = '#' + item.id;
    if (item.isLab) {
      if (onOpenLab) onOpenLab();
      return;
    }

    if (activeTab === 'lab' && setActiveTab) {
      setActiveTab('overview');
      setTimeout(() => {
        const el = document.getElementById(item.id);
        if (el) el.scrollIntoView({ behavior: 'smooth' });
      }, 60);
    } else {
      const el = document.getElementById(item.id);
      if (el) el.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <nav
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        zIndex: 50,
        background: 'linear-gradient(180deg, rgba(255, 255, 255, 0.85) 0%, rgba(255, 255, 255, 0.68) 100%)',
        backdropFilter: 'blur(20px) saturate(180%)',
        WebkitBackdropFilter: 'blur(20px) saturate(180%)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.85)',
        boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 -1px 0 0 rgba(255, 255, 255, 0.6)',
        transition: 'all 0.25s ease',
      }}
    >
      <div
        style={{
          maxWidth: '1600px',
          margin: '0 auto',
          padding: '0 32px',
          height: '56px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        {/* Left: Brand Identity */}
        <a
          href="#home"
          onClick={(e) => {
            e.preventDefault();
            handleItemClick(NAV_ITEMS[0]);
          }}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            textDecoration: 'none',
          }}
        >
          {/* Liquid Glass Scientific Reticle Logo */}
          <div
            style={{
              width: '22px',
              height: '22px',
              border: '1.5px solid #20F329',
              borderRadius: '6px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              backgroundColor: 'rgba(32, 243, 41, 0.15)',
              boxShadow: '0 0 10px rgba(32, 243, 41, 0.2)',
            }}
          >
            <div
              style={{
                width: '6px',
                height: '6px',
                borderRadius: '50%',
                backgroundColor: '#20F329',
                boxShadow: '0 0 6px #20F329',
              }}
            />
          </div>
          <span
            style={{
              fontFamily: "'Manrope', 'Sora', sans-serif",
              fontSize: '14px',
              fontWeight: 700,
              letterSpacing: '-0.02em',
              color: '#0F1914',
            }}
          >
            MICROCOUNT <span style={{ color: '#128A17', fontWeight: 800 }}>AI</span>
          </span>
        </a>

        {/* Desktop Navigation Links */}
        <div
          className="hidden lg:flex"
          style={{
            alignItems: 'center',
            gap: '24px',
          }}
        >
          {NAV_ITEMS.map((item) => {
            const isLabActive = item.isLab && activeTab === 'lab';
            return (
              <button
                key={item.label}
                onClick={() => handleItemClick(item)}
                style={{
                  background: isLabActive ? 'rgba(32, 243, 41, 0.14)' : 'none',
                  border: isLabActive ? '1px solid rgba(32, 243, 41, 0.3)' : '1px solid transparent',
                  padding: '6px 12px',
                  borderRadius: '6px',
                  position: 'relative',
                  fontFamily: "'Manrope', sans-serif",
                  fontSize: '12px',
                  fontWeight: isLabActive ? 700 : 600,
                  letterSpacing: '0.04em',
                  color: isLabActive ? '#0F7414' : '#57625E',
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                }}
                onMouseEnter={(e) => {
                  if (!isLabActive) {
                    e.currentTarget.style.color = '#0F1914';
                    e.currentTarget.style.backgroundColor = 'rgba(240, 244, 238, 0.8)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isLabActive) {
                    e.currentTarget.style.color = '#57625E';
                    e.currentTarget.style.backgroundColor = 'transparent';
                  }
                }}
              >
                {item.label}
                {isLabActive && (
                  <div
                    style={{
                      position: 'absolute',
                      bottom: '-2px',
                      left: '20%',
                      right: '20%',
                      height: '2px',
                      backgroundColor: '#20F329',
                      borderRadius: '2px',
                      boxShadow: '0 0 6px rgba(32, 243, 41, 0.8)',
                    }}
                  />
                )}
              </button>
            );
          })}
        </div>

        {/* Right: CTA Action */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
          }}
        >
          <button
            onClick={onOpenLab}
            className="btn-emerald"
            style={{
              padding: '7px 16px',
              fontSize: '11px',
              fontFamily: "'IBM Plex Mono', monospace",
              fontWeight: 700,
              letterSpacing: '0.06em',
            }}
          >
            <span>START ANALYSIS</span>
            <span style={{ fontSize: '13px', marginLeft: '2px' }}>→</span>
          </button>

          {/* Mobile Hamburger Button */}
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="lg:hidden"
            style={{
              background: 'rgba(240, 244, 238, 0.8)',
              border: '1px solid rgba(229, 233, 228, 0.8)',
              borderRadius: '6px',
              color: '#0F1914',
              cursor: 'pointer',
              padding: '6px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
            aria-label="Toggle navigation menu"
          >
            {mobileOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {/* Mobile Dropdown Menu */}
      {mobileOpen && (
        <div
          className="lg:hidden"
          style={{
            backgroundColor: 'rgba(255, 255, 255, 0.95)',
            backdropFilter: 'blur(16px)',
            borderBottom: '1px solid rgba(229, 233, 228, 0.8)',
            padding: '16px 24px',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
            boxShadow: '0 8px 24px rgba(10, 30, 15, 0.08)',
          }}
        >
          {NAV_ITEMS.map((item) => (
            <button
              key={item.label}
              onClick={() => handleItemClick(item)}
              style={{
                textAlign: 'left',
                padding: '10px 12px',
                background: item.isLab && activeTab === 'lab' ? 'rgba(32, 243, 41, 0.15)' : 'none',
                border: 'none',
                borderRadius: '6px',
                fontFamily: "'Manrope', sans-serif",
                fontSize: '13px',
                fontWeight: 600,
                color: item.isLab && activeTab === 'lab' ? '#0F7414' : '#0F1914',
                cursor: 'pointer',
              }}
            >
              {item.label}
            </button>
          ))}
        </div>
      )}
    </nav>
  );
}
