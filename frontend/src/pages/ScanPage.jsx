import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  Camera,
  CheckCircle2,
  MapPin,
  RefreshCw,
  ScanLine,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import { captureNativePhoto, compressImageFile, getIsOnline, isNativeApp } from '../utils/mobile';

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const MAX_MB = 10;

export default function ScanPage() {
  const { language, t } = useLanguage();
  const { user } = useAuth();
  const navigate = useNavigate();

  const fileInputRef = useRef(null);
  const mobileCamInputRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [location, setLocation] = useState(user?.location || '');
  const [dragging, setDragging] = useState(false);
  const [cameraActive, setCameraActive] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user?.location && !location) setLocation(user.location);
  }, [user]);

  useEffect(() => {
    return () => {
      stopCamera();
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((tr) => tr.stop());
      streamRef.current = null;
    }
    setCameraActive(false);
  };

  const applyFile = (selected) => {
    setError('');
    if (!selected) return;
    if (!ALLOWED_TYPES.includes(selected.type) && !/\.(jpe?g|png|webp)$/i.test(selected.name)) {
      setError('Unsupported file format. Please upload JPG, JPEG, PNG, or WEBP.');
      return;
    }
    if (selected.size > MAX_MB * 1024 * 1024) {
      setError(`Image exceeds ${MAX_MB} MB limit. Please choose a smaller photo.`);
      return;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
    stopCamera();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    applyFile(dropped);
  };

  const startCamera = async () => {
    setError('');
    if (isNativeApp()) {
      try {
        const captured = await captureNativePhoto('camera');
        if (captured) applyFile(captured);
        return;
      } catch (err) {
        setError(err.message || 'Camera permission denied.');
        return;
      }
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      mobileCamInputRef.current?.click();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 } },
        audio: false,
      });
      streamRef.current = stream;
      setCameraActive(true);
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.play().catch(() => {});
        }
      }, 60);
    } catch {
      // Fall back to native mobile camera file picker
      mobileCamInputRef.current?.click();
    }
  };

  const captureFromVideo = () => {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const captured = new File([blob], `leaf-capture-${Date.now()}.jpg`, { type: 'image/jpeg' });
        applyFile(captured);
      },
      'image/jpeg',
      0.92
    );
  };

  const clearImage = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(null);
    setPreviewUrl('');
    setError('');
    if (fileInputRef.current) fileInputRef.current.value = '';
    if (mobileCamInputRef.current) mobileCamInputRef.current.value = '';
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setError('');
    const online = await getIsOnline();
    if (!online) {
      setError(
        language === 'en'
          ? 'You are offline. Please turn on internet to scan a new leaf photo.'
          : 'आप ऑफलाइन हैं। नई फसल जांच के लिए कृपया इंटरनेट चालू करें।'
      );
      return;
    }
    setAnalyzing(true);
    try {
      // Compress large field photos client-side before upload (fast on 2G/3G networks)
      const optimized = await compressImageFile(file, { maxSide: 1280, quality: 0.82 });
      const fd = new FormData();
      fd.append('file', optimized);
      fd.append('language', language);
      if (location.trim()) fd.append('location', location.trim());
      const result = await api.scanLeaf(fd);
      navigate(`/results/${result.id}`, { state: { initialScan: result } });
    } catch (err) {
      setError(err.message || 'Analysis failed. Please try again in a moment.');
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 880 }}>
      <div className="section-header" style={{ marginBottom: 24 }}>
        <span className="section-eyebrow">
          <ScanLine size={15} />
          {language === 'en' ? 'AI Crop Scanner' : 'AI फसल जांच'}
        </span>
        <h1 className="section-title">{t('scanTitle')}</h1>
        <p className="section-subtitle">{t('scanSubtitle')}</p>
      </div>

      <div className="alert alert-success" style={{ marginBottom: 18, alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
        <span style={{ fontSize: '0.88rem' }}>
          <strong>{language === 'en' ? 'Want +22% to +37% better real-field accuracy?' : 'बेहतर सटीकता (+22%–37% रियल फ़ील्ड बूस्ट) चाहते हैं?'}</strong>{' '}
          {language === 'en'
            ? 'Use our Crop Selector on Unified Scanner (all 65 live crops).'
            : 'यूनिफ़ाइड स्कैनर पर अपनी फसल चुनकर (सभी 65 लाइव फसलें) जांच करें।'}
        </span>
        <Link to="/unified-scan" className="btn btn-primary btn-sm">
          {language === 'en' ? 'Open Crop Selector →' : 'फसल चुनकर स्कैन करें →'}
        </Link>
      </div>

      {/* Hidden inputs */}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp"
        className="sr-only"
        onChange={(e) => applyFile(e.target.files?.[0])}
      />
      <input
        ref={mobileCamInputRef}
        type="file"
        accept="image/*"
        capture="environment"
        className="sr-only"
        onChange={(e) => applyFile(e.target.files?.[0])}
      />

      <div className="card" style={{ padding: 20 }}>
        {!cameraActive && !previewUrl && (
          <div
            className={`dropzone${dragging ? ' dragging' : ''}`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') fileInputRef.current?.click();
            }}
          >
            <div
              className="icon-box icon-box-green"
              style={{ width: 62, height: 62, margin: '0 auto 14px', borderRadius: 18 }}
            >
              <Upload size={28} />
            </div>
            <h2 style={{ margin: '0 0 6px', fontSize: '1.15rem', color: 'var(--color-primary)' }}>
              {t('scanDropTitle')}
            </h2>
            <p style={{ margin: '0 0 20px', color: 'var(--color-text-muted)', fontSize: '0.9rem' }}>
              {t('scanDropSub')}
            </p>
            <div
              style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 10 }}
              onClick={(e) => e.stopPropagation()}
            >
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => fileInputRef.current?.click()}
              >
                <Upload size={18} />
                <span>{t('scanGalleryBtn')}</span>
              </button>
              <button type="button" className="btn btn-outline" onClick={startCamera}>
                <Camera size={18} />
                <span>{t('scanCameraBtn')}</span>
              </button>
            </div>
          </div>
        )}

        {cameraActive && (
          <div>
            <div className="preview-wrap">
              <video ref={videoRef} playsInline muted autoPlay />
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 10, marginTop: 14 }}>
              <button type="button" className="btn btn-primary" onClick={captureFromVideo}>
                <Camera size={18} />
                <span>{t('scanCaptureBtn')}</span>
              </button>
              <button type="button" className="btn btn-outline" onClick={stopCamera}>
                <X size={18} />
                <span>{t('scanCancelCam')}</span>
              </button>
            </div>
          </div>
        )}

        {previewUrl && !cameraActive && (
          <div>
            <div className="preview-wrap">
              <img src={previewUrl} alt="Selected crop leaf preview" />
            </div>
            <div
              style={{
                display: 'flex',
                flexWrap: 'wrap',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: 10,
                marginTop: 12,
              }}
            >
              <span style={{ fontSize: '0.86rem', color: 'var(--color-text-muted)' }}>
                {file?.name} • {((file?.size || 0) / 1024).toFixed(0)} KB
              </span>
              <div style={{ display: 'flex', gap: 8 }}>
                <button
                  type="button"
                  className="btn btn-outline btn-sm"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={analyzing}
                >
                  <RefreshCw size={15} />
                  <span>{t('scanReplaceBtn')}</span>
                </button>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  onClick={clearImage}
                  disabled={analyzing}
                >
                  <Trash2 size={15} />
                  <span>{t('scanRemoveBtn')}</span>
                </button>
              </div>
            </div>
          </div>
        )}

        <div className="field" style={{ marginTop: 20, marginBottom: 18 }}>
          <label htmlFor="scan-location">{t('scanLocationLabel')}</label>
          <div style={{ position: 'relative' }}>
            <MapPin
              size={16}
              style={{
                position: 'absolute',
                left: 12,
                top: '50%',
                transform: 'translateY(-50%)',
                color: 'var(--color-text-muted)',
              }}
            />
            <input
              id="scan-location"
              type="text"
              className="input"
              style={{ paddingLeft: 36 }}
              placeholder={t('scanLocationPlaceholder')}
              value={location}
              onChange={(e) => setLocation(e.target.value)}
            />
          </div>
        </div>

        {error && (
          <div className="alert alert-danger" style={{ marginBottom: 16 }}>
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{error}</span>
          </div>
        )}

        {analyzing && (
          <div style={{ marginBottom: 16 }}>
            <div className="alert alert-info" style={{ marginBottom: 12 }}>
              <ScanLine size={18} style={{ flexShrink: 0 }} />
              <span>{t('scanAnalyzing')}</span>
            </div>
            <div className="skeleton" style={{ height: 14, width: '75%', marginBottom: 8 }} />
            <div className="skeleton" style={{ height: 14, width: '55%' }} />
          </div>
        )}

        <button
          type="button"
          className="btn btn-primary btn-lg btn-block"
          disabled={!file || analyzing}
          onClick={handleAnalyze}
        >
          <ScanLine size={20} />
          <span>{analyzing ? t('scanAnalyzing') : t('scanAnalyzeBtn')}</span>
        </button>
      </div>

      {/* Tips card */}
      <div className="card" style={{ marginTop: 20, background: 'var(--color-primary-soft)', borderColor: 'var(--color-primary-border)' }}>
        <h3 style={{ margin: '0 0 12px', fontSize: '1.02rem', color: 'var(--color-primary)' }}>
          {t('scanTipsTitle')}
        </h3>
        <div style={{ display: 'grid', gap: 8 }}>
          {[t('scanTip1'), t('scanTip2'), t('scanTip3')].map((tip, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 8, fontSize: '0.92rem', color: 'var(--color-text)' }}>
              <CheckCircle2 size={17} color="var(--color-primary)" style={{ flexShrink: 0, marginTop: 2 }} />
              <span>{tip}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
