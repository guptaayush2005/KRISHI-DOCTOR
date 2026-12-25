import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, GraduationCap, ShieldCheck } from 'lucide-react';
import { api, setStoredToken } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function ExpertAuthPage() {
  const { verifySession } = useAuth();
  const { language } = useLanguage();
  const hi = language !== 'en';
  const navigate = useNavigate();

  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [form, setForm] = useState({
    name: '',
    phone: '',
    qualification: '',
    specialization: '',
    experience_years: '2',
    organization: '',
    registration_no: '',
    state: '',
    district: '',
    consultation_fee_inr: '200',
    languages: 'hi,en',
    bio: '',
  });
  const [certificate, setCertificate] = useState(null);
  const [photo, setPhoto] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const data = await api.expertLogin({ email, password });
      setStoredToken(data.access_token);
      await verifySession();
      navigate('/expert/dashboard');
    } catch (err) {
      setError(err.message || 'Expert login failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const fd = new FormData();
      fd.append('name', form.name);
      fd.append('email', email);
      fd.append('phone', form.phone);
      fd.append('password', password);
      fd.append('qualification', form.qualification);
      fd.append('specialization', form.specialization);
      fd.append('experience_years', form.experience_years || '0');
      if (form.organization) fd.append('organization', form.organization);
      if (form.registration_no) fd.append('registration_no', form.registration_no);
      if (form.state) fd.append('state', form.state);
      if (form.district) fd.append('district', form.district);
      fd.append('consultation_fee_inr', form.consultation_fee_inr || '0');
      fd.append('languages', form.languages);
      if (form.bio) fd.append('bio', form.bio);
      if (certificate) fd.append('certificate', certificate);
      if (photo) fd.append('photo', photo);
      const data = await api.expertRegister(fd);
      setStoredToken(data.access_token);
      await verifySession();
      navigate('/expert/dashboard');
    } catch (err) {
      setError(err.message || 'Expert registration failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: mode === 'register' ? 760 : 480 }}>
      <div className="card" style={{ padding: 28 }}>
        <div style={{ textAlign: 'center', marginBottom: 20 }}>
          <span className="icon-box icon-box-green" style={{ margin: '0 auto 10px', width: 52, height: 52 }}>
            <GraduationCap size={28} />
          </span>
          <h1 style={{ margin: '0 0 6px', fontSize: '1.5rem', color: 'var(--color-primary)' }}>
            {mode === 'login'
              ? hi ? 'कृषि विशेषज्ञ लॉगिन पोर्टल' : 'Agricultural Expert Portal'
              : hi ? 'कृषि विशेषज्ञ पंजीकरण' : 'Register as Agricultural Expert'}
          </h1>
          <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
            {hi ? 'एडमिन सत्यापन के बाद ही आप किसानों से लाइव चैट कर सकेंगे।' : 'Expert accounts require administrator verification before appearing as verified.'}
          </p>
        </div>

        {error && (
          <div className="alert alert-danger" style={{ marginBottom: 16 }}>
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{error}</span>
          </div>
        )}

        {mode === 'login' ? (
          <form onSubmit={handleLogin}>
            <div className="field"><label>Email</label><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div>
            <div className="field"><label>Password</label><input className="input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
            <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={submitting}>
              {submitting ? 'Signing in...' : hi ? 'विशेषज्ञ लॉगिन' : 'Sign In as Expert'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleRegister}>
            <div className="grid-2">
              <div className="field"><label>Full Name *</label><input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div className="field"><label>Mobile Number *</label><input className="input" type="tel" required value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
              <div className="field"><label>Email *</label><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div>
              <div className="field"><label>Password *</label><input className="input" type="password" required minLength={6} value={password} onChange={(e) => setPassword(e.target.value)} /></div>
              <div className="field"><label>Educational Qualification *</label><input className="input" required placeholder="e.g., M.Sc. Agronomy / PhD Plant Pathology" value={form.qualification} onChange={(e) => setForm({ ...form, qualification: e.target.value })} /></div>
              <div className="field"><label>Agricultural Specialization *</label><input className="input" required placeholder="e.g., Vegetable Diseases, Soil Science" value={form.specialization} onChange={(e) => setForm({ ...form, specialization: e.target.value })} /></div>
              <div className="field"><label>Experience (Years)</label><input className="input" type="number" min="0" max="70" value={form.experience_years} onChange={(e) => setForm({ ...form, experience_years: e.target.value })} /></div>
              <div className="field"><label>Organization / KVK</label><input className="input" value={form.organization} onChange={(e) => setForm({ ...form, organization: e.target.value })} /></div>
              <div className="field"><label>Registration No. (optional)</label><input className="input" value={form.registration_no} onChange={(e) => setForm({ ...form, registration_no: e.target.value })} /></div>
              <div className="field"><label>State *</label><input className="input" required placeholder="e.g., Uttar Pradesh" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} /></div>
              <div className="field"><label>District *</label><input className="input" required placeholder="e.g., Lucknow" value={form.district} onChange={(e) => setForm({ ...form, district: e.target.value })} /></div>
              <div className="field"><label>Consultation Fee (₹, 0 = Free)</label><input className="input" type="number" min="0" max="50000" value={form.consultation_fee_inr} onChange={(e) => setForm({ ...form, consultation_fee_inr: e.target.value })} /></div>
              <div className="field"><label>Languages Supported</label><input className="input" value={form.languages} onChange={(e) => setForm({ ...form, languages: e.target.value })} /></div>
              <div className="field"><label>Profile Photograph</label><input className="input" type="file" accept="image/jpeg,image/png,image/webp" onChange={(e) => setPhoto(e.target.files?.[0] || null)} /></div>
            </div>
            <div className="field"><label>Degree / Verification Certificate (PDF or Image)</label><input className="input" type="file" accept=".pdf,image/jpeg,image/png,image/webp" onChange={(e) => setCertificate(e.target.files?.[0] || null)} /></div>
            <div className="field"><label>Short Introduction</label><textarea className="textarea" placeholder="Brief intro about your crops, expertise & experience" value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} /></div>
            <div className="alert alert-info" style={{ marginBottom: 14 }}>
              <ShieldCheck size={18} style={{ flexShrink: 0 }} />
              <span>Your application starts as <strong>Pending Verification</strong>. An administrator reviews credentials before enabling Online live chat.</span>
            </div>
            <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={submitting}>
              {submitting ? 'Submitting...' : hi ? 'आवेदन जमा करें' : 'Submit Expert Application'}
            </button>
          </form>
        )}

        <div style={{ marginTop: 18, textAlign: 'center', fontSize: '0.9rem' }}>
          <button
            type="button"
            onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError(''); }}
            style={{ border: 'none', background: 'none', color: 'var(--color-primary)', fontWeight: 700, cursor: 'pointer' }}
          >
            {mode === 'login' ? (hi ? 'नए विशेषज्ञ? पंजीकरण करें' : 'New Expert? Apply Here') : (hi ? 'पहले से खाता है? लॉगिन करें' : 'Already registered? Sign In')}
          </button>
          <div style={{ marginTop: 8 }}>
            <Link to="/auth" style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
              {hi ? 'किसान लॉगिन पर जाएं →' : 'Go to Farmer Sign In →'}
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
