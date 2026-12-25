import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Landmark, RefreshCw, Search, TrendingUp } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function MandiAndSchemesPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [filters, setFilters] = useState({ states: [], commodities: [] });
  const [state, setState] = useState('');
  const [commodity, setCommodity] = useState('');
  const [search, setSearch] = useState('');
  const [mandiData, setMandiData] = useState({ rates: [], count: 0, last_synced_at: null, official_links: [] });
  const [loadingMandi, setLoadingMandi] = useState(true);

  const [schemeData, setSchemeData] = useState({ updates: [], count: 0, last_synced_at: null });
  const [loadingSchemes, setLoadingSchemes] = useState(true);
  const [error, setError] = useState('');

  const loadMandi = async (refresh = false) => {
    setLoadingMandi(true);
    setError('');
    try {
      const res = await api.mandiRates({ state, commodity, search: search.trim(), limit: 50, refresh });
      setMandiData(res);
    } catch (err) {
      setError(err.message || 'Could not load live mandi rates.');
    } finally {
      setLoadingMandi(false);
    }
  };

  const loadSchemes = async (refresh = false) => {
    setLoadingSchemes(true);
    try {
      const res = await api.govtSchemeUpdates({ lang: hi ? 'hi' : 'en', limit: 18, refresh });
      setSchemeData(res);
    } catch {
      // keep existing items quietly
    } finally {
      setLoadingSchemes(false);
    }
  };

  useEffect(() => {
    api.mandiFilters().then(setFilters).catch(() => {});
    loadSchemes(false);
  }, [hi]);

  useEffect(() => {
    loadMandi(false);
  }, [state, commodity]);

  const handleSearch = (e) => {
    e.preventDefault();
    loadMandi(false);
  };

  const fmtPrice = (val) => (val != null ? `₹${Number(val).toLocaleString('en-IN')}` : '-');
  const fmtDate = (iso) => (iso ? String(iso).slice(0, 16).replace('T', ' ') : '');

  return (
    <div className="container section">
      {/* HEADER */}
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 20 }}>
        <div>
          <span className="section-eyebrow">
            <TrendingUp size={14} /> {hi ? 'भारत सरकार Agmarknet लाइव डेटा' : 'Govt. of India Agmarknet Live Data'}
          </span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'लाइव मंडी भाव और नई सरकारी योजनाएं' : 'Live Mandi Rates & Latest Govt. Schemes'}
          </h1>
          <p style={{ margin: '6px 0 0', color: 'var(--color-text-secondary)', fontSize: '0.94rem' }}>
            {hi
              ? 'अपने राज्य और फसल का आज का मंडी भाव (₹/क्विंटल) देखें और सरकार की ताज़ा किसान योजनाएं एक ही जगह पढ़ें।'
              : 'Check today’s APMC mandi prices (₹/quintal) by state and crop, plus auto-updated official farmer scheme announcements.'}
          </p>
        </div>
        <Link to="/sahayata-kendra" className="btn btn-outline btn-sm">
          <Landmark size={16} />
          <span>{hi ? 'सरकारी सहायता केंद्र' : 'Govt Help Center'}</span>
        </Link>
      </div>

      {/* SIMPLE FILTER BAR */}
      <form onSubmit={handleSearch} className="card" style={{ marginBottom: 20 }}>
        <div className="grid-4" style={{ alignItems: 'end', gap: 12 }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="mandi-state">{hi ? 'राज्य चुनें (State)' : 'Select State'}</label>
            <select id="mandi-state" className="select" value={state} onChange={(e) => setState(e.target.value)}>
              <option value="">{hi ? 'सभी राज्य' : 'All States'}</option>
              {(filters.states || []).map((st) => (
                <option key={st} value={st}>{st}</option>
              ))}
            </select>
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="mandi-crop">{hi ? 'फसल चुनें (Crop)' : 'Select Crop'}</label>
            <select id="mandi-crop" className="select" value={commodity} onChange={(e) => setCommodity(e.target.value)}>
              <option value="">{hi ? 'सभी फसलें' : 'All Crops'}</option>
              {(filters.commodities || []).map((c) => (
                <option key={c.en} value={c.en}>{hi ? `${c.hi} (${c.en})` : c.en}</option>
              ))}
            </select>
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="mandi-search">{hi ? 'मंडी / जिला खोजें' : 'Search Market / District'}</label>
            <input
              id="mandi-search"
              className="input"
              placeholder={hi ? 'जैसे: लखनऊ, नासिक...' : 'e.g., Lucknow, Nashik...'}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', gap: 8 }}>
            <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
              <Search size={16} />
              <span>{hi ? 'खोजें' : 'Search'}</span>
            </button>
            <button type="button" className="btn btn-outline" onClick={() => loadMandi(true)} disabled={loadingMandi} title="Refresh live prices">
              <RefreshCw size={16} />
            </button>
          </div>
        </div>
      </form>

      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}
      {mandiData.notice && <div className="alert alert-warning" style={{ marginBottom: 14 }}>{mandiData.notice}</div>}

      {/* LIVE MANDI TABLE */}
      <div className="card" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 12 }}>
          <h2 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.15rem' }}>
            {hi ? `आज के मंडी भाव (${mandiData.count})` : `Today’s Mandi Prices (${mandiData.count})`}
          </h2>
          <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
            {mandiData.last_synced_at ? `${hi ? 'अपडेट:' : 'Synced:'} ${fmtDate(mandiData.last_synced_at)}` : ''} • {mandiData.source}
          </div>
        </div>

        {loadingMandi ? (
          <div className="skeleton" style={{ height: 220 }} />
        ) : mandiData.rates.length === 0 ? (
          <div style={{ textAlign: 'center', padding: 28, color: 'var(--color-text-secondary)' }}>
            <p style={{ margin: '0 0 12px' }}>
              {hi
                ? 'इस फ़िल्टर के लिए अभी कोई मंडी भाव उपलब्ध नहीं है। कोई नकली रेट नहीं दिखाया जाता — कृपया राज्य/फसल बदलें या नीचे आधिकारिक पोर्टल खोलें।'
                : 'No mandi records matched this filter right now. Try selecting All States / All Crops or check the official portals below.'}
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', gap: 10, flexWrap: 'wrap' }}>
              <a href="https://agmarknet.gov.in/" target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
                Agmarknet <ExternalLink size={14} />
              </a>
              <a href="https://www.enam.gov.in/web/dashboard/trade-data" target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
                e-NAM Live Rates <ExternalLink size={14} />
              </a>
            </div>
          </div>
        ) : (
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{hi ? 'फसल (Crop)' : 'Crop'}</th>
                  <th>{hi ? 'मंडी / जिला' : 'Mandi / District'}</th>
                  <th>{hi ? 'राज्य' : 'State'}</th>
                  <th>{hi ? 'न्यूनतम' : 'Min'}</th>
                  <th>{hi ? 'अधिकतम' : 'Max'}</th>
                  <th>{hi ? 'मुख्य भाव (₹/क्विंटल)' : 'Modal Rate (₹/Q)'}</th>
                  <th>{hi ? 'तारीख' : 'Date'}</th>
                </tr>
              </thead>
              <tbody>
                {mandiData.rates.map((r) => (
                  <tr key={r.id}>
                    <td>
                      <strong style={{ color: 'var(--color-primary)' }}>{r.commodity}</strong>
                      {r.variety && <div style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>{r.variety}</div>}
                    </td>
                    <td>
                      <strong>{r.market}</strong>
                      {r.district && <div style={{ fontSize: '0.76rem', color: 'var(--color-text-muted)' }}>{r.district}</div>}
                    </td>
                    <td>{r.state}</td>
                    <td>{fmtPrice(r.min_price)}</td>
                    <td>{fmtPrice(r.max_price)}</td>
                    <td><span className="badge badge-healthy" style={{ fontSize: '0.88rem' }}>{fmtPrice(r.modal_price)}</span></td>
                    <td style={{ fontSize: '0.8rem', whiteSpace: 'nowrap' }}>{r.arrival_date || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div style={{ marginTop: 14, display: 'flex', flexWrap: 'wrap', gap: 10, fontSize: '0.82rem' }}>
          <a href="https://agmarknet.gov.in/" target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">
            Agmarknet Official Portal <ExternalLink size={13} />
          </a>
          <a href="https://www.enam.gov.in/web/dashboard/trade-data" target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">
            e-NAM Trade Data <ExternalLink size={13} />
          </a>
        </div>
      </div>

      {/* AUTO-UPDATED GOVT SCHEMES FEED */}
      <div className="card">
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 14 }}>
          <div>
            <h2 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.2rem' }}>
              {hi ? 'सरकार की ताज़ा किसान योजनाएं (ऑटो-अपडेट)' : 'Latest Govt. Farmer Schemes (Auto-Updated)'}
            </h2>
            <p style={{ margin: '4px 0 0', fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
              {hi
                ? 'प्रेस इन्फॉर्मेशन ब्यूरो (pib.gov.in) और कृषि योजना फ़ीड से हर 6 घंटे में अपने-आप अपडेट।'
                : 'Auto-synced every 6 hours from official PIB (pib.gov.in) and recent agriculture scheme feeds.'}
            </p>
          </div>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => loadSchemes(true)} disabled={loadingSchemes}>
            <RefreshCw size={14} />
            <span>{hi ? 'अभी अपडेट करें' : 'Sync Now'}</span>
          </button>
        </div>

        {loadingSchemes ? (
          <div className="skeleton" style={{ height: 180 }} />
        ) : schemeData.updates.length === 0 ? (
          <p style={{ margin: 0, color: 'var(--color-text-muted)' }}>
            {hi ? 'अभी कोई नई घोषणा लोड नहीं हो सकी। स्थायी योजनाओं के लिए सहायता केंद्र देखें।' : 'No recent announcements loaded right now. Visit the Govt Help Center for verified standing schemes.'}
          </p>
        ) : (
          <div className="grid-2" style={{ gap: 14 }}>
            {schemeData.updates.map((u) => (
              <a
                key={u.id}
                href={u.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="card card-hover"
                style={{ padding: 14, display: 'flex', flexDirection: 'column', gap: 6, color: 'inherit', textDecoration: 'none' }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                  <span className={`badge ${u.is_official_pib ? 'badge-healthy' : 'badge-info'}`}>
                    {u.is_official_pib ? '✓ Official PIB' : (hi ? 'योजना अपडेट' : 'Scheme Update')}
                  </span>
                  <span style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>
                    {u.published_at ? u.published_at.slice(0, 16) : ''}
                  </span>
                </div>
                <strong style={{ color: 'var(--color-primary)', fontSize: '0.94rem', lineHeight: 1.4 }}>{u.title}</strong>
                <div style={{ marginTop: 'auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                  <span>{u.source_name}</span>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: 'var(--color-primary)', fontWeight: 700 }}>
                    {hi ? 'पढ़ें' : 'Read'} <ExternalLink size={12} />
                  </span>
                </div>
              </a>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
