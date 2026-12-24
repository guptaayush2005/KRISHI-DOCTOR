import { useEffect, useState } from 'react';
import { Bookmark, BookmarkCheck, Flag, MessageSquare, PlusCircle, Search, Send, ThumbsUp, Users } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

const CATEGORIES = [
  { id: 'diseases', label: 'Crop Diseases' },
  { id: 'fertilizers', label: 'Fertilizers' },
  { id: 'irrigation', label: 'Irrigation' },
  { id: 'soil', label: 'Soil Health' },
  { id: 'organic', label: 'Organic Farming' },
  { id: 'schemes', label: 'Govt. Schemes' },
  { id: 'modern', label: 'Modern Agriculture' },
];

export default function CommunityPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [posts, setPosts] = useState([]);
  const [showNew, setShowNew] = useState(false);
  const [filterCat, setFilterCat] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [form, setForm] = useState({ title: '', body: '', category: 'diseases', crop_tag: 'tomato', author_name: '' });
  const [file, setFile] = useState(null);
  const [replyDrafts, setReplyDrafts] = useState({});
  const [replyTarget, setReplyTarget] = useState({});
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.listCommunityPosts({ category: filterCat, search: searchQuery.trim() });
      setPosts(res.posts || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [filterCat, searchQuery]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const fd = new FormData();
      fd.append('title', form.title);
      fd.append('body', form.body);
      fd.append('category', form.category);
      fd.append('crop_tag', form.crop_tag);
      if (form.author_name.trim()) fd.append('author_name', form.author_name.trim());
      if (file) fd.append('file', file);
      await api.createCommunityPost(fd);
      setForm({ title: '', body: '', category: 'diseases', crop_tag: 'tomato', author_name: '' });
      setFile(null);
      setShowNew(false);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleReply = async (postId) => {
    const body = (replyDrafts[postId] || '').trim();
    if (!body) return;
    setError('');
    try {
      await api.nestedReply(postId, { body, parent_reply_id: replyTarget[postId] || null });
      setReplyDrafts((prev) => ({ ...prev, [postId]: '' }));
      setReplyTarget((prev) => ({ ...prev, [postId]: null }));
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSavePost = async (postId) => {
    await api.saveCommunityPost(postId).catch(() => {});
    load();
  };

  const handleLikePost = async (postId) => {
    await api.likeCommunityPost(postId).catch(() => {});
    load();
  };

  const handleLikeReply = async (replyId) => {
    await api.likeCommunityReply(replyId).catch(() => {});
    load();
  };

  const handleReport = async (postId) => {
    await api.reportCommunityPost(postId).catch(() => {});
    setNotice(hi ? 'सामग्री रिपोर्ट कर दी गई है। एडमिन इसकी समीक्षा करेंगे।' : 'Post reported for moderator review.');
    load();
  };

  return (
    <div className="container section" style={{ maxWidth: 920 }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 22 }}>
        <div>
          <span className="section-eyebrow"><Users size={14} /> Farmer Community</span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'किसान समुदाय मंच' : 'Farmer Community Q&A'}
          </h1>
          <p className="section-subtitle" style={{ textAlign: 'left' }}>
            {hi ? 'सवाल पूछें, फसल की फोटो साझा करें, और अन्य किसानों से अनुभव जानें।' : 'Ask farming questions, share crop photos, reply to peers, and report misleading posts.'}
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowNew((v) => !v)}>
          <PlusCircle size={18} />
          <span>{hi ? 'नया सवाल पूछें' : 'Ask Question'}</span>
        </button>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}
      {notice && <div className="alert alert-info" style={{ marginBottom: 14 }}>{notice}</div>}

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 16 }}>
        <div style={{ position: 'relative', flex: '1 1 220px' }}>
          <Search size={15} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
          <input className="input" style={{ paddingLeft: 34 }} placeholder={hi ? 'चर्चा खोजें...' : 'Search discussions...'} value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} />
        </div>
        <select className="select" style={{ maxWidth: 200 }} value={filterCat} onChange={(e) => setFilterCat(e.target.value)}>
          <option value="">{hi ? 'सभी श्रेणियां' : 'All Categories'}</option>
          {CATEGORIES.map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}
        </select>
      </div>

      {showNew && (
        <form onSubmit={handleCreate} className="card" style={{ marginBottom: 20 }}>
          <div className="grid-3">
            <div className="field">
              <label>{hi ? 'शीर्षक *' : 'Title *'}</label>
              <input className="input" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'श्रेणी' : 'Category'}</label>
              <select className="select" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {CATEGORIES.map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}
              </select>
            </div>
            <div className="field">
              <label>{hi ? 'फसल टैग' : 'Crop Tag'}</label>
              <select className="select" value={form.crop_tag} onChange={(e) => setForm({ ...form, crop_tag: e.target.value })}>
                <option value="tomato">Tomato</option>
                <option value="potato">Potato</option>
                <option value="bell_pepper">Bell Pepper</option>
                <option value="wheat">Wheat</option>
                <option value="rice">Rice</option>
                <option value="general">General</option>
              </select>
            </div>
          </div>
          <div className="field">
            <label>{hi ? 'विवरण / अनुभव *' : 'Question / Experience *'}</label>
            <textarea className="textarea" required value={form.body} onChange={(e) => setForm({ ...form, body: e.target.value })} />
          </div>
          <div className="grid-2">
            <div className="field">
              <label>{hi ? 'आपका नाम (वैकल्पिक)' : 'Your Name (optional)'}</label>
              <input className="input" value={form.author_name} onChange={(e) => setForm({ ...form, author_name: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'फसल की फोटो (वैकल्पिक)' : 'Crop Photo (optional)'}</label>
              <input type="file" accept="image/jpeg,image/png,image/webp" className="input" onChange={(e) => setFile(e.target.files?.[0] || null)} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary">
            {hi ? 'पोस्ट साझा करें' : 'Publish Post'}
          </button>
        </form>
      )}

      {loading ? (
        <div className="skeleton" style={{ height: 180 }} />
      ) : posts.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 36 }}>
          <p style={{ color: 'var(--color-text-secondary)' }}>
            {hi ? 'अभी कोई समुदाय पोस्ट नहीं है। पहला सवाल पूछकर शुरुआत करें!' : 'No community discussions yet. Ask the first question!'}
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: 16 }}>
          {posts.map((p) => (
            <article key={p.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                <div>
                  <strong style={{ color: 'var(--color-primary)', fontSize: '1.08rem' }}>{p.title}</strong>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                    {p.author_name} • {String(p.created_at || '').slice(0, 10)}
                  </div>
                </div>
                {p.crop_tag && <span className="badge badge-healthy">{p.crop_tag}</span>}
              </div>

              <p style={{ margin: '8px 0 12px', whiteSpace: 'pre-wrap' }}>{p.body}</p>
              {p.image_url && (
                <img src={resolveMediaUrl(p.image_url)} alt={p.title} style={{ maxHeight: 280, borderRadius: 12, marginBottom: 12, objectFit: 'cover' }} />
              )}

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, paddingBottom: 12, borderBottom: '1px solid var(--color-border)' }}>
                <button type="button" className="btn btn-outline btn-sm" onClick={() => handleLikePost(p.id)}>
                  <ThumbsUp size={14} /> <span>{p.likes_count}</span>
                </button>
                <button type="button" className={`btn btn-sm ${p.is_saved ? 'btn-secondary' : 'btn-outline'}`} onClick={() => handleSavePost(p.id)}>
                  {p.is_saved ? <BookmarkCheck size={14} /> : <Bookmark size={14} />}
                  <span>{p.is_saved ? (hi ? 'सहेजा' : 'Saved') : (hi ? 'सहेजें' : 'Save')}</span>
                </button>
                <span className="badge badge-neutral"><MessageSquare size={13} /> {p.reply_count}</span>
                {p.category && <span className="badge badge-info">{p.category}</span>}
                <button type="button" className="btn btn-ghost btn-sm" onClick={() => handleReport(p.id)} style={{ marginLeft: 'auto', color: 'var(--color-danger)' }}>
                  <Flag size={14} /> <span>{hi ? 'रिपोर्ट' : 'Report'}</span>
                </button>
              </div>

              <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
                {p.replies?.map((r) => (
                  <div
                    key={r.id}
                    style={{
                      background: 'var(--color-surface-alt)',
                      padding: 10,
                      borderRadius: 10,
                      fontSize: '0.9rem',
                      marginLeft: r.parent_reply_id ? 24 : 0,
                      borderLeft: r.parent_reply_id ? '3px solid var(--color-primary-border)' : 'none',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                      <strong>{r.author_name}</strong>
                      <div style={{ display: 'flex', gap: 4 }}>
                        <button type="button" className="btn btn-ghost btn-sm" style={{ padding: '2px 8px', fontSize: '0.76rem' }} onClick={() => setReplyTarget((prev) => ({ ...prev, [p.id]: r.id }))}>
                          Reply
                        </button>
                        <button type="button" className="btn btn-ghost btn-sm" style={{ padding: '2px 8px', fontSize: '0.78rem' }} onClick={() => handleLikeReply(r.id)}>
                          <ThumbsUp size={12} /> {r.likes_count}
                        </button>
                      </div>
                    </div>
                    <div>{r.body}</div>
                  </div>
                ))}

                {replyTarget[p.id] && (
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.78rem', color: 'var(--color-primary)' }}>
                    <span>Replying to comment #{replyTarget[p.id]}</span>
                    <button type="button" onClick={() => setReplyTarget((prev) => ({ ...prev, [p.id]: null }))} style={{ border: 'none', background: 'none', cursor: 'pointer', color: 'var(--color-danger)' }}>Cancel</button>
                  </div>
                )}

                <div style={{ display: 'flex', gap: 8, marginTop: 4 }}>
                  <input
                    className="input"
                    style={{ flex: 1 }}
                    placeholder={hi ? 'अपना उत्तर लिखें...' : 'Write a helpful reply...'}
                    value={replyDrafts[p.id] || ''}
                    onChange={(e) => setReplyDrafts((prev) => ({ ...prev, [p.id]: e.target.value }))}
                  />
                  <button type="button" className="btn btn-primary btn-sm" onClick={() => handleReply(p.id)}>
                    <Send size={15} />
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
