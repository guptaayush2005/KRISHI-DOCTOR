import { useState } from 'react';
import { CloudRain, Droplets, MapPin, Thermometer, Wind, Search } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function WeatherWidget({ compact = false }) {
  const { t } = useLanguage();
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [weather, setWeather] = useState(null);
  const [error, setError] = useState('');

  const handleSearch = async (e) => {
    e.preventDefault();
    const cleaned = query.trim();
    if (!cleaned) return;
    setLoading(true);
    setError('');
    try {
      const data = await api.weather({ location: cleaned });
      setWeather(data);
    } catch (err) {
      setError(err.message || 'Could not fetch weather');
      setWeather(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card" style={{ padding: compact ? 18 : 24 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 14 }}>
        <span className="icon-box icon-box-yellow" style={{ width: 40, height: 40, marginBottom: 0 }}>
          <CloudRain size={20} />
        </span>
        <div>
          <h3 style={{ margin: 0, fontSize: '1.08rem', color: 'var(--color-primary)' }}>
            {t('weatherTitle')}
          </h3>
        </div>
      </div>

      <form onSubmit={handleSearch} style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
        <div style={{ position: 'relative', flex: '1 1 220px' }}>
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
            type="text"
            className="input"
            style={{ paddingLeft: 36 }}
            placeholder={t('weatherPlaceholder')}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
        <button type="submit" className="btn btn-primary" disabled={loading || !query.trim()}>
          <Search size={17} />
          <span>{loading ? t('weatherLoading') : t('weatherBtn')}</span>
        </button>
      </form>

      {error && (
        <div className="alert alert-danger" style={{ marginTop: 14 }}>
          {error}
        </div>
      )}

      {weather && (
        <div style={{ marginTop: 18 }}>
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 8,
              marginBottom: 14,
            }}
          >
            <strong style={{ color: 'var(--color-primary)', fontSize: '1rem' }}>
              {weather.location?.name}
              {weather.location?.state ? `, ${weather.location.state}` : ''}
            </strong>
            <span className="badge badge-info">{weather.description}</span>
          </div>

          <div className="grid-4" style={{ gap: 10 }}>
            <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <Thermometer size={14} /> {t('weatherTemp')}
              </div>
              <strong style={{ fontSize: '1.2rem' }}>{weather.temperature} °C</strong>
            </div>
            <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <Droplets size={14} /> {t('weatherHumidity')}
              </div>
              <strong style={{ fontSize: '1.2rem' }}>{weather.humidity}%</strong>
            </div>
            <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <CloudRain size={14} /> {t('weatherRain')}
              </div>
              <strong style={{ fontSize: '1.2rem' }}>{weather.rain} mm</strong>
            </div>
            <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <Wind size={14} /> {t('weatherWind')}
              </div>
              <strong style={{ fontSize: '1.2rem' }}>{weather.wind_speed} km/h</strong>
            </div>
          </div>

          {weather.general_advice?.length > 0 && (
            <div style={{ display: 'grid', gap: 8, marginTop: 14 }}>
              {weather.general_advice.map((tip, idx) => (
                <div
                  key={idx}
                  className={`alert ${weather.humidity >= 80 ? 'alert-warning' : 'alert-info'}`}
                  style={{ padding: '10px 14px', fontSize: '0.88rem' }}
                >
                  {tip}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
