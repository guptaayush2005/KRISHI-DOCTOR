import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  Bookmark,
  CheckCircle2,
  Download,
  Eye,
  GitCompare,
  ScanLine,
  Search,
  Trash2,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { cacheData, readCachedData } from '../utils/mobile';

const PIE_COLORS = ['#22C55E', '#DC2626', '#EAB308'];

export default function DashboardPage() {
  const { language, t } = useLanguage();
  const navigate = useNavigate();

  const [stats, setStats] = useState(null);
  const [scans, setScans] = useState([]);
  const [filter, setFilter] = useState('all');
  const [cropFilter, setCropFilter] = useState('');
  const [diseaseFilter, setDiseaseFilter] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedIds, setSelectedIds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [statsRes, scansRes] = await Promise.all([
        api.dashboardStats(language),
        api.listScans({
          lang: language,
          savedOnly: filter === 'saved',
          statusFilter: filter === 'healthy' || filter === 'diseased' ? filter : '',
          crop: cropFilter,
          disease: diseaseFilter,
          search: searchQuery.trim(),
        }),
      ]);
      setStats(statsRes);
      setScans(scansRes.scans || []);
      cacheData('dashboard_stats', statsRes).catch(() => {});
      cacheData('dashboard_scans', scansRes.scans || []).catch(() => {});
    } catch (err) {
      // Offline fallback: load previously saved/cached dashboard data clearly marked
      const [cStats, cScans] = await Promise.all([
        readCachedData('dashboard_stats'),
        readCachedData('dashboard_scans'),
      ]);
      if (cStats?.data || cScans?.data) {
        if (cStats?.data) setStats(cStats.data);
        if (cScans?.data) setScans(cScans.data);
        setError(`Showing cached offline data (saved ${String(cStats?.cachedAt || cScans?.cachedAt || '').slice(0, 16).replace('T', ' ')}). Connect to refresh.`);
      } else {
        setError(err.message || 'Could not load dashboard.');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const timer = setTimeout(() => {
      loadData();
    }, searchQuery ? 250 : 0);
    return () => clearTimeout(timer);
  }, [language, filter, cropFilter, diseaseFilter, searchQuery]);

  const handleDelete = async (scanId) => {
    try {
      await api.deleteScan(scanId);
      setSelectedIds((prev) => prev.filter((id) => id !== scanId));
      loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleSelect = (id) => {
    setSelectedIds((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id);
      if (prev.length >= 2) return [prev[1], id];
      return [...prev, id];
    });
  };

  const handleCompare = () => {
    if (selectedIds.length === 2) {
      navigate(`/compare?a=${selectedIds[0]}&b=${selectedIds[1]}`);
    }
  };

  const totals = stats?.totals || {
    total_scans: 0,
    healthy_crops: 0,
    diseased_reports: 0,
    low_confidence: 0,
    not_plant: 0,
    saved_reports: 0,
  };

  const healthPieData = [
    { name: t('statHealthy'), value: totals.healthy_crops },
    { name: t('statDiseased'), value: totals.diseased_reports },
    { name: t('lblReviewOther'), value: totals.low_confidence + totals.not_plant },
  ].filter((d) => d.value > 0);

  return (
    <div className="container section">
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: 12,
          marginBottom: 24,
        }}
      >
        <div>
          <h1 style={{ margin: 0, fontSize: 'clamp(1.5rem, 3vw, 2.1rem)', color: 'var(--color-primary)' }}>
            {t('dashTitle')}
          </h1>
          <p style={{ margin: '4px 0 0', color: 'var(--color-text-secondary)', fontSize: '0.94rem' }}>
            {t('dashSubtitle')}
          </p>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          {selectedIds.length === 2 && (
            <button type="button" className="btn btn-secondary" onClick={handleCompare}>
              <GitCompare size={18} />
              <span>{t('btnCompareSelected')}</span>
            </button>
          )}
          <Link to="/live-experts" className="btn btn-outline">
            <span>{language !== 'en' ? 'कृषि विशेषज्ञ से बात करें' : 'Talk to Agriculture Expert'}</span>
          </Link>
          <Link to="/scan" className="btn btn-primary">
            <ScanLine size={18} />
            <span>{t('heroCtaPrimary')}</span>
          </Link>
        </div>
      </div>

      {error && (
        <div className="alert alert-danger" style={{ marginBottom: 18 }}>
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* KPI CARDS */}
      <div className="grid-4" style={{ marginBottom: 24 }}>
        <div className="card">
          <div className="icon-box" style={{ width: 42, height: 42, marginBottom: 10 }}>
            <Activity size={20} />
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
            {t('statTotal')}
          </div>
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-primary)' }}>
            {loading && !stats ? '—' : totals.total_scans}
          </div>
        </div>

        <div className="card">
          <div className="icon-box icon-box-green" style={{ width: 42, height: 42, marginBottom: 10 }}>
            <CheckCircle2 size={20} />
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
            {t('statHealthy')}
          </div>
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-secondary-dark)' }}>
            {loading && !stats ? '—' : totals.healthy_crops}
          </div>
        </div>

        <div className="card">
          <div className="icon-box" style={{ width: 42, height: 42, marginBottom: 10, background: 'var(--color-danger-soft)', color: 'var(--color-danger)' }}>
            <AlertTriangle size={20} />
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
            {t('statDiseased')}
          </div>
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-danger)' }}>
            {loading && !stats ? '—' : totals.diseased_reports}
          </div>
        </div>

        <div className="card">
          <div className="icon-box icon-box-yellow" style={{ width: 42, height: 42, marginBottom: 10 }}>
            <Bookmark size={20} />
          </div>
          <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
            {t('statSaved')}
          </div>
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-accent-dark)' }}>
            {loading && !stats ? '—' : totals.saved_reports}
          </div>
        </div>
      </div>

      {/* RECENTLY ANALYZED CROPS CHIPS */}
      {stats?.recent_crops?.length > 0 && (
        <div className="card" style={{ marginBottom: 20, padding: '14px 20px' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 10 }}>
            <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)' }}>
              {t('recentCropsTitle')}:
            </strong>
            {stats.recent_crops.map((rc) => (
              <button
                key={rc.crop_key}
                type="button"
                className={`badge ${rc.last_status === 'healthy' ? 'badge-healthy' : rc.last_status === 'diseased' ? 'badge-diseased' : 'badge-neutral'}`}
                style={{ border: 'none', cursor: 'pointer', padding: '6px 12px' }}
                onClick={() => setCropFilter(cropFilter === rc.crop_key ? '' : rc.crop_key)}
              >
                {rc.name}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* CHARTS */}
      {totals.total_scans > 0 && (
        <div className="grid-3" style={{ marginBottom: 24 }}>
          <div className="card">
            <h2 style={{ margin: '0 0 14px', fontSize: '1rem', color: 'var(--color-primary)' }}>
              {t('chartHealth')}
            </h2>
            <div style={{ width: '100%', height: 220 }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={healthPieData} dataKey="value" nameKey="name" innerRadius={48} outerRadius={78} paddingAngle={3}>
                    {healthPieData.map((entry, idx) => (
                      <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h2 style={{ margin: '0 0 14px', fontSize: '1rem', color: 'var(--color-primary)' }}>
              {t('chartMonthly')}
            </h2>
            <div style={{ width: '100%', height: 220 }}>
              <ResponsiveContainer>
                <BarChart data={stats?.monthly_activity || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8e0" />
                  <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="healthy" name={t('filterHealthy')} stackId="a" fill="#22C55E" radius={[0, 0, 0, 0]} />
                  <Bar dataKey="diseased" name={t('filterDiseased')} stackId="a" fill="#DC2626" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h2 style={{ margin: '0 0 14px', fontSize: '1rem', color: 'var(--color-primary)' }}>
              {t('chartDiseases')}
            </h2>
            {stats?.disease_breakdown?.length > 0 ? (
              <div style={{ width: '100%', height: 220 }}>
                <ResponsiveContainer>
                  <BarChart data={stats.disease_breakdown.slice(0, 5)} layout="vertical" margin={{ left: 6, right: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8e0" />
                    <XAxis type="number" allowDecimals={false} />
                    <YAxis dataKey="name" type="category" width={98} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#14532D" radius={[0, 8, 8, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: 24 }}>
                {t('statusHealthy')} — 0
              </p>
            )}
          </div>
        </div>
      )}

      {/* SMART SCAN HISTORY */}
      <div className="card">
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: 10,
            marginBottom: 14,
          }}
        >
          <h2 style={{ margin: 0, fontSize: '1.12rem', color: 'var(--color-primary)' }}>
            {t('recentScans')}
          </h2>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {[
              { id: 'all', label: t('filterAll') },
              { id: 'healthy', label: t('filterHealthy') },
              { id: 'diseased', label: t('filterDiseased') },
              { id: 'saved', label: t('filterSaved') },
            ].map((f) => (
              <button
                key={f.id}
                type="button"
                className={`btn btn-sm ${filter === f.id ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setFilter(f.id)}
              >
                {f.label}
              </button>
            ))}
          </div>
        </div>

        {/* SEARCH + CROP + DISEASE FILTERS */}
        <div className="grid-3" style={{ gap: 10, marginBottom: 16 }}>
          <div style={{ position: 'relative' }}>
            <Search
              size={16}
              style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }}
            />
            <input
              type="text"
              className="input"
              style={{ paddingLeft: 36 }}
              placeholder={t('lblSearchPlaceholder')}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          <select className="select" value={cropFilter} onChange={(e) => setCropFilter(e.target.value)}>
            <option value="">{t('lblAllCrops')}</option>
            {(stats?.crop_breakdown || []).map((c) => (
              <option key={c.crop_key} value={c.crop_key}>{c.name} ({c.count})</option>
            ))}
          </select>

          <select className="select" value={diseaseFilter} onChange={(e) => setDiseaseFilter(e.target.value)}>
            <option value="">{t('lblAllDiseases')}</option>
            {(stats?.disease_breakdown || []).map((d) => (
              <option key={d.prediction_key} value={d.prediction_key}>{d.name} ({d.count})</option>
            ))}
          </select>
        </div>

        {selectedIds.length > 0 && (
          <div className="alert alert-info" style={{ marginBottom: 14, justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap' }}>
            <span>
              {selectedIds.length}/2 — #{selectedIds.join(', #')}
            </span>
            {selectedIds.length === 2 && (
              <button type="button" className="btn btn-primary btn-sm" onClick={handleCompare}>
                <GitCompare size={15} />
                <span>{t('btnCompareSelected')}</span>
              </button>
            )}
          </div>
        )}

        {loading && (
          <div style={{ display: 'grid', gap: 10 }}>
            <div className="skeleton" style={{ height: 54 }} />
            <div className="skeleton" style={{ height: 54 }} />
          </div>
        )}

        {!loading && scans.length === 0 && (
          <div style={{ textAlign: 'center', padding: '36px 16px', color: 'var(--color-text-secondary)' }}>
            <p style={{ margin: '0 0 16px' }}>{t('emptyScans')}</p>
            <Link to="/scan" className="btn btn-primary">
              <ScanLine size={18} />
              <span>{t('heroCtaPrimary')}</span>
            </Link>
          </div>
        )}

        {!loading && scans.length > 0 && (
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th style={{ width: 42 }}>Cmp</th>
                  <th>{t('lblPhotoCol')}</th>
                  <th>{t('resultCrop')}</th>
                  <th>{t('resultDisease')}</th>
                  <th>{t('resultConfidence')}</th>
                  <th>{t('lblStatusCol')}</th>
                  <th>{t('lblActionsCol')}</th>
                </tr>
              </thead>
              <tbody>
                {scans.map((s) => (
                  <tr key={s.id}>
                    <td>
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(s.id)}
                        onChange={() => toggleSelect(s.id)}
                        aria-label={`Select report ${s.id} to compare`}
                      />
                    </td>
                    <td>
                      <img
                        src={resolveMediaUrl(s.image_url)}
                        alt={s.crop_name || 'Scan'}
                        style={{ width: 48, height: 48, objectFit: 'cover', borderRadius: 10 }}
                      />
                    </td>
                    <td><strong>{s.crop_name || '—'}</strong></td>
                    <td>{s.disease_name || s.status}</td>
                    <td>{s.confidence_pct}%</td>
                    <td>
                      <span
                        className={`badge ${
                          s.status === 'healthy'
                            ? 'badge-healthy'
                            : s.status === 'diseased'
                            ? 'badge-diseased'
                            : 'badge-warning'
                        }`}
                      >
                        {s.status === 'healthy'
                          ? t('statusHealthy')
                          : s.status === 'diseased'
                          ? t('statusDiseased')
                          : s.status === 'not_plant'
                          ? t('statusNotPlant')
                          : t('statusLowConf')}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <Link to={`/results/${s.id}`} className="btn btn-outline btn-sm">
                          <Eye size={14} />
                          <span>{t('viewReport')}</span>
                        </Link>
                        <button
                          type="button"
                          className="btn btn-outline btn-sm"
                          onClick={() => api.downloadPdfAuthenticated(s.id).catch((e) => setError(e.message))}
                          aria-label={t('btnDownloadPdf')}
                          title={t('btnDownloadPdf')}
                        >
                          <Download size={14} />
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDelete(s.id)}
                          aria-label={t('deleteBtn')}
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
