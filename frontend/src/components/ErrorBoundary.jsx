import { Component } from 'react';

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, message: '' };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, message: error?.message || 'Unexpected error' };
  }

  componentDidCatch() {
    // Keep UI recoverable on WebView / mobile without crashing blank
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          style={{
            minHeight: '100vh',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: 24,
            background: '#f8fafc',
            color: '#0f172a',
            textAlign: 'center',
            fontFamily: 'system-ui, sans-serif',
          }}
        >
          <h1 style={{ color: '#14532d', fontSize: '1.35rem', marginBottom: 8 }}>
            KRISHI DOCTOR
          </h1>
          <p style={{ maxWidth: 360, fontSize: '0.95rem', color: '#475569', marginBottom: 16 }}>
            ऐप लोड करने में समस्या आई। कृपया नीचे दिया बटन दबाकर दोबारा खोलें।
            <br />
            Something went wrong while loading the app. Please tap Retry.
          </p>
          {this.state.message && (
            <p style={{ maxWidth: 360, fontSize: '0.78rem', color: '#991b1b', marginBottom: 18 }}>
              {this.state.message}
            </p>
          )}
          <button
            type="button"
            onClick={() => window.location.reload()}
            style={{
              background: '#14532d',
              color: '#fff',
              border: 'none',
              borderRadius: 10,
              padding: '12px 24px',
              fontSize: '0.95rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Retry / दोबारा खोलें
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
