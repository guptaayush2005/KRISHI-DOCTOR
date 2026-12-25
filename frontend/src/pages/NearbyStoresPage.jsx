import { useState } from 'react';
import { ExternalLink, LocateFixed, MapPin, Navigation, PhoneCall, Search, Store } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function NearbyStoresPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [location, setLocation] = useState('');
  const [radiusKm, setRadiusKm] = useState('15');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const runSearch = async ({ locText = '', lat = null, lon = null }) => {
    setLoading(true);
    setError('');
    try {
      const data = await api.nearbyStores({
        location: locText,
        lat,
        lon,
        radiusKm: Number(radiusKm),
      });
      setResult(data);
    } catch (err) {
      setError(err.message || (hi ? 'दुकानें खोजने में समस्या आई।' : 'Could not search nearby stores.'));
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!location.trim()) return;
    runSearch({ locText: location.trim() });
  };

  const handleUseGps = () => {
    if (!navigator.geolocation) {
      setError(hi ? 'आपके फ़ोन में GPS उपलब्ध नहीं है।' : 'GPS location is not supported on this device.');
      return;
    }
    setLoading(true);
    setError('');
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        runSearch({ lat: pos.coords.latitude, lon: pos.coords.longitude });
      },
      () => {
        setLoading(false);
        setError(hi ? 'लोकेशन की अनुमति नहीं मिली — कृपया अपना जिला/शहर लिखें।' : 'Location permission denied — please type your city or district.');
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  };

  const gmapFallback = location.trim()
    ? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`beej khad fertilizer seed shop near ${location.trim()}`)}`
    : 'https://www.google.com/maps/search/?api=1&query=seed+fertilizer+shop+near+me';

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 22 }}>
        <span className="section-eyebrow">
          <Store size={14} /> {hi ? 'लाइव मैप खोज' : 'Live Map Finder'}
        </span>
        <h1 className="section-title">
          {hi ? 'नज़दीकी बीज-खाद भंडार' : 'Nearby Seed & Fertilizer Stores'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'अपने गाँव, शहर या GPS लोकेशन से नज़दीकी बीज, खाद, IFFCO केंद्र और कीटनाशक की दुकानें खोजें।'
            : 'Find real nearby seed, fertilizer, IFFCO Kendra, and agri-input shops using GPS or your city/district.'}
        </p>
      </div>

      {/* SEARCH FORM */}
      <form onSubmit={handleSubmit} className="card" style={{ marginBottom: 20 }}>
        <div className="grid-4" style={{ gap: 12, alignItems: 'end' }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="store-loc">{hi ? 'गाँव / शहर / जिला' : 'City / District / Village'}</label>
            <input
              id="store-loc"
              className="input"
              placeholder={hi ? 'जैसे: लखनऊ, पटना, नासिक...' : 'e.g., Lucknow, Patna, Nashik...'}
              value={location}
              onChange={(e) => setLocation(e.target.value)}
            />
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="store-radius">{hi ? 'दूरी (Radius)' : 'Search Radius'}</label>
            <select id="store-radius" className="select" value={radiusKm} onChange={(e) => setRadiusKm(e.target.value)}>
              <option value="5">5 km</option>
              <option value="15">15 km</option>
              <option value="30">30 km</option>
            </select>
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading || !location.trim()}>
            <Search size={17} />
            <span>{loading ? (hi ? 'खोज रहे हैं...' : 'Searching...') : (hi ? 'दुकान खोजें' : 'Find Stores')}</span>
          </button>

          <button type="button" className="btn btn-secondary" onClick={handleUseGps} disabled={loading}>
            <LocateFixed size={17} />
            <span>{hi ? 'मेरी लोकेशन (GPS)' : 'Use My GPS'}</span>
          </button>
        </div>
      </form>

      {error && (
        <div className="alert alert-danger" style={{ marginBottom: 14, display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
          <span>{error}</span>
          <a href={gmapFallback} target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
            <Navigation size={14} />
            <span>{hi ? 'Google Maps पर देखें' : 'Open Google Maps'}</span>
          </a>
        </div>
      )}

      {/* RESULTS */}
      {loading && <div className="skeleton" style={{ height: 180, marginBottom: 16 }} />}

      {!loading && result && (
        <div style={{ display: 'grid', gap: 16 }}>
          <div className="card" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
            <div>
              <strong style={{ color: 'var(--color-primary)', fontSize: '1.05rem' }}>
                <MapPin size={16} style={{ display: 'inline', verticalAlign: 'middle', marginRight: 4 }} />
                {result.location} ({result.radius_km} km)
              </strong>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                {result.count} {hi ? 'दुकानें मिलीं' : 'stores found'} • {result.source}
              </div>
            </div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              <a href={result.google_maps_search_url} target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
                <span>{hi ? 'Google Maps पर सभी देखें' : 'View All on Google Maps'}</span>
                <ExternalLink size={13} />
              </a>
              <a href={result.iffco_search_url} target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
                <span>{hi ? 'IFFCO केंद्र खोजें' : 'Find IFFCO Kendra'}</span>
                <ExternalLink size={13} />
              </a>
            </div>
          </div>

          {result.stores.length === 0 ? (
            <div className="card" style={{ textAlign: 'center', padding: 28 }}>
              <p style={{ margin: '0 0 14px', color: 'var(--color-text-secondary)' }}>
                {result.source_unavailable
                  ? (hi ? 'लाइव मैप सेवा अभी व्यस्त है। सीधे Google Maps पर अपने पास की बीज-खाद दुकानें देखें।' : 'Map service is busy right now. Tap below to open live seed & fertilizer stores on Google Maps.')
                  : (hi ? 'इस क्षेत्र में ओपन-मैप पर अभी दुकानें दर्ज नहीं हैं। सीधे Google Maps पर सभी नज़दीकी दुकानें देखें।' : 'No stores are mapped in OpenStreetMap for this radius yet. Open Google Maps below for complete local listings.')}
              </p>
              <a href={result.google_maps_search_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary">
                <Navigation size={16} />
                <span>{hi ? 'Google Maps पर नज़दीकी दुकानें खोलें' : 'Open Nearby Stores on Google Maps'}</span>
              </a>
            </div>
          ) : (
            <div className="grid-2">
              {result.stores.map((s) => (
                <article key={s.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                    <h2 style={{ margin: 0, fontSize: '1.04rem', color: 'var(--color-primary)' }}>{s.name}</h2>
                    <span className="badge badge-healthy" style={{ flexShrink: 0 }}>{s.distance_km} km</span>
                  </div>
                  <span className="badge badge-info" style={{ alignSelf: 'flex-start' }}>{s.category}</span>
                  {s.address && (
                    <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
                      {s.address}
                    </div>
                  )}
                  {s.opening_hours && (
                    <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                      {hi ? 'समय:' : 'Hours:'} {s.opening_hours}
                    </div>
                  )}
                  <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 'auto', paddingTop: 6 }}>
                    <a href={s.maps_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary btn-sm">
                      <Navigation size={14} />
                      <span>{hi ? 'रास्ता देखें' : 'Directions'}</span>
                    </a>
                    {s.phone && (
                      <a href={`tel:${s.phone.replace(/[^\d+]/g, '')}`} className="btn btn-secondary btn-sm">
                        <PhoneCall size={14} />
                        <span>{s.phone}</span>
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>
      )}

      {!loading && !result && (
        <div className="card" style={{ textAlign: 'center', padding: 28 }}>
          <p style={{ margin: '0 0 14px', color: 'var(--color-text-secondary)' }}>
            {hi
              ? 'ऊपर अपना शहर/जिला लिखें या GPS बटन दबाएँ — आप सीधे Google Maps पर भी नज़दीकी बीज-खाद की दुकानें देख सकते हैं।'
              : 'Enter your city/district above or tap GPS — you can also open live listings directly on Google Maps.'}
          </p>
          <a href={gmapFallback} target="_blank" rel="noopener noreferrer" className="btn btn-outline">
            <Navigation size={16} />
            <span>{hi ? 'Google Maps पर बीज-खाद दुकानें देखें' : 'Search on Google Maps'}</span>
          </a>
        </div>
      )}
    </div>
  );
}
