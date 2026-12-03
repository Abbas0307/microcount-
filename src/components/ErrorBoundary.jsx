import React from 'react';
import { AlertTriangle, RefreshCw, Home } from 'lucide-react';

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('MicroCount AI Caught Rendering Exception:', error, errorInfo);
    this.setState({ errorInfo });
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
    window.location.hash = '#home';
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.handleReset);
      }

      return (
        <div
          style={{
            minHeight: '100vh',
            backgroundColor: '#F5F6F2',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '32px 16px',
            fontFamily: "'Inter', 'Manrope', system-ui, sans-serif",
            color: '#18211F',
          }}
        >
          <div
            style={{
              maxWidth: '680px',
              width: '100%',
              backgroundColor: '#FFFFFF',
              borderRadius: '12px',
              border: '1px solid #E5E9E4',
              boxShadow: '0 4px 24px rgba(25, 45, 35, 0.08)',
              padding: '40px',
            }}
          >
            {/* Header with icon */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '20px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '8px',
                  backgroundColor: '#FDF2F2',
                  border: '1px solid #FCD4D4',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#C94B4B',
                  flexShrink: 0,
                }}
              >
                <AlertTriangle size={24} />
              </div>
              <div>
                <span
                  style={{
                    display: 'block',
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    fontWeight: 600,
                    letterSpacing: '0.1em',
                    color: '#C94B4B',
                    textTransform: 'uppercase',
                    marginBottom: '4px',
                  }}
                >
                  Scientific Runtime Diagnostics
                </span>
                <h1
                  style={{
                    fontSize: '22px',
                    fontWeight: 700,
                    color: '#18211F',
                    margin: 0,
                    letterSpacing: '-0.02em',
                  }}
                >
                  Workstation Component Recovered
                </h1>
              </div>
            </div>

            <p
              style={{
                fontSize: '14px',
                lineHeight: 1.6,
                color: '#52605B',
                marginBottom: '24px',
              }}
            >
              An unexpected interface rendering exception was intercepted safely by the MicroCount AI diagnostic monitor. The core CV engine and background models remain protected.
            </p>

            {/* Error Message Box */}
            <div
              style={{
                backgroundColor: '#FAFAF8',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '16px',
                marginBottom: '28px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '12px',
                color: '#C94B4B',
                overflowX: 'auto',
                lineHeight: 1.5,
              }}
            >
              <strong>Error:</strong> {this.state.error?.toString() || 'Unknown runtime exception'}
            </div>

            {/* Recovery actions */}
            <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
              <button
                onClick={this.handleReset}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  backgroundColor: '#20F329',
                  color: '#FFFFFF',
                  border: 'none',
                  borderRadius: '6px',
                  padding: '12px 20px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'background-color 0.15s ease',
                }}
                onMouseOver={(e) => (e.currentTarget.style.backgroundColor = '#11634E')}
                onMouseOut={(e) => (e.currentTarget.style.backgroundColor = '#167D63')}
              >
                <RefreshCw size={15} />
                Reload Workstation
              </button>

              <button
                onClick={() => {
                  this.setState({ hasError: false, error: null });
                  window.location.hash = '#home';
                }}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  backgroundColor: '#FFFFFF',
                  color: '#52605B',
                  border: '1px solid #D8DED6',
                  borderRadius: '6px',
                  padding: '12px 20px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'background-color 0.15s ease',
                }}
                onMouseOver={(e) => (e.currentTarget.style.backgroundColor = '#F5F6F2')}
                onMouseOut={(e) => (e.currentTarget.style.backgroundColor = '#FFFFFF')}
              >
                <Home size={15} />
                Return to Overview
              </button>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
