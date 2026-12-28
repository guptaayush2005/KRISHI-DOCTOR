import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { Bot, Mic, MicOff, PlusCircle, RotateCcw, Send, Sparkles, Square, Volume2, VolumeX } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

const SESSION_KEY = 'krishi_doctor_chat_session';

const LANG_LOCALE_MAP = {
  hi: 'hi-IN',
  en: 'en-IN',
  bho: 'hi-IN',
  pa: 'pa-IN',
  mr: 'mr-IN',
  gu: 'gu-IN',
  bn: 'bn-IN',
  ta: 'ta-IN',
  te: 'te-IN',
  kn: 'kn-IN',
  ml: 'ml-IN',
  or: 'or-IN',
  es: 'es-ES',
  fr: 'fr-FR',
  ar: 'ar-SA',
};

function getSessionId() {
  try {
    let sid = localStorage.getItem(SESSION_KEY);
    if (!sid) {
      sid = `session-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      localStorage.setItem(SESSION_KEY, sid);
    }
    return sid;
  } catch {
    return `session-${Date.now()}`;
  }
}

export default function AssistantPage() {
  const { language, t } = useLanguage();
  const location = useLocation();
  const endRef = useRef(null);
  const recognitionRef = useRef(null);

  const [sessionId, setSessionId] = useState(getSessionId);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState(location.state?.prompt || '');
  const [loading, setLoading] = useState(false);
  const [engineLabel, setEngineLabel] = useState('');
  const [listening, setListening] = useState(false);
  const [speakingId, setSpeakingId] = useState(null);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [error, setError] = useState('');
  const [voiceNote, setVoiceNote] = useState('');

  const quickPrompts = [
    t('chatQ1'),
    t('chatQ2'),
    t('chatQ3'),
    t('chatQ4'),
    t('chatQ5'),
    t('chatQ6'),
  ];

  useEffect(() => {
    api
      .chatHistory(sessionId)
      .then((res) => {
        if (res.messages?.length) {
          setMessages(res.messages);
          const lastBot = [...res.messages].reverse().find((m) => m.role === 'assistant');
          if (lastBot?.engine) setEngineLabel(lastBot.engine);
        }
      })
      .catch(() => {});
  }, [sessionId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  useEffect(() => {
    return () => {
      stopSpeaking();
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {
          // ignore
        }
      }
    };
  }, []);

  const stopSpeaking = () => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setSpeakingId(null);
  };

  const speakText = (text, id = 'latest') => {
    setVoiceNote('');
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setVoiceNote(t('voiceNoTts'));
      return;
    }
    window.speechSynthesis.cancel();

    const locale = LANG_LOCALE_MAP[language] || 'hi-IN';
    const langPrefix = locale.split('-')[0].toLowerCase();
    const voices = window.speechSynthesis.getVoices();
    const matchedVoice =
      voices.find((v) => v.lang.toLowerCase() === locale.toLowerCase()) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(langPrefix)) ||
      (langPrefix !== 'en' ? voices.find((v) => v.lang.toLowerCase().startsWith('hi')) : null);

    if (!matchedVoice && voices.length > 0 && langPrefix !== 'en') {
      setVoiceNote(t('voiceNoTts'));
    }

    const utterance = new SpeechSynthesisUtterance(text.replace(/[•*#]/g, ' '));
    utterance.lang = matchedVoice?.lang || locale;
    if (matchedVoice) utterance.voice = matchedVoice;
    utterance.rate = 0.96;

    utterance.onstart = () => setSpeakingId(id);
    utterance.onend = () => setSpeakingId(null);
    utterance.onerror = () => setSpeakingId(null);
    window.speechSynthesis.speak(utterance);
  };

  const sendMessage = async (textToSend) => {
    const clean = (textToSend ?? input).trim();
    if (!clean || loading) return;
    setError('');
    setInput('');
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: 'user', content: clean }]);
    setLoading(true);
    try {
      let res;
      try {
        res = await api.ragChat({ message: clean, language, session_id: sessionId });
      } catch {
        res = await api.chat({
          message: clean,
          language,
          session_id: sessionId,
          context_disease: location.state?.contextDisease || null,
          context_crop: location.state?.contextCrop || null,
        });
      }
      setEngineLabel(res.engine || '');
      const botId = `a-${Date.now()}`;
      setMessages((prev) => [
        ...prev,
        { id: botId, role: 'assistant', content: res.reply, engine: res.engine, sources: res.sources || [] },
      ]);
      if (autoSpeak) {
        speakText(res.reply, botId);
      }
    } catch (err) {
      setError(err.message || 'Could not reach AI assistant.');
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = () => {
    stopSpeaking();
    const sid = `session-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    try {
      localStorage.setItem(SESSION_KEY, sid);
    } catch {
      // ignore
    }
    setSessionId(sid);
    setMessages([]);
    setError('');
  };

  const toggleVoiceInput = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Speech-to-text is not supported in this browser. Try Chrome or Edge on Android/Desktop.');
      return;
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    stopSpeaking();
    setError('');
    const recognition = new SpeechRecognition();
    recognitionRef.current = recognition;
    recognition.lang = LANG_LOCALE_MAP[language] || 'hi-IN';
    recognition.interimResults = false;
    recognition.continuous = false;
    setListening(true);
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || '';
      if (transcript) {
        setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
      }
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  return (
    <div className="container section" style={{ maxWidth: 920, paddingTop: 24, paddingBottom: 24 }}>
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
        <div>
          <h1 style={{ margin: 0, fontSize: 'clamp(1.4rem, 3vw, 1.9rem)', color: 'var(--color-primary)' }}>
            {t('chatTitle')}
          </h1>
          <p style={{ margin: '2px 0 0', fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
            {t('chatSubtitle')}
          </p>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
          <button
            type="button"
            className={`btn btn-sm ${autoSpeak ? 'btn-secondary' : 'btn-outline'}`}
            onClick={() => {
              if (autoSpeak) stopSpeaking();
              setAutoSpeak((v) => !v);
            }}
          >
            {autoSpeak ? <Volume2 size={15} /> : <VolumeX size={15} />}
            <span>{t('voiceAutoSpeak')}</span>
          </button>

          {speakingId && (
            <button type="button" className="btn btn-danger btn-sm" onClick={stopSpeaking}>
              <Square size={14} />
              <span>{t('voiceStop')}</span>
            </button>
          )}

          {engineLabel && (
            <span className="badge badge-info">
              <Sparkles size={13} />
              <span>{engineLabel === 'gemini' ? 'Gemini AI' : 'Agri KB'}</span>
            </span>
          )}

          <button type="button" className="btn btn-outline btn-sm" onClick={handleNewChat}>
            <PlusCircle size={15} />
            <span>{t('chatClear')}</span>
          </button>
        </div>
      </div>

      {voiceNote && (
        <div className="alert alert-info" style={{ marginBottom: 12, padding: '8px 14px', fontSize: '0.85rem' }}>
          {voiceNote}
        </div>
      )}

      <div className="chat-shell">
        <div className="chat-messages">
          {messages.length === 0 && (
            <div style={{ margin: 'auto', maxWidth: 560, textAlign: 'center', padding: '16px 8px' }}>
              <div
                className="icon-box icon-box-green"
                style={{ width: 58, height: 58, borderRadius: 18, margin: '0 auto 14px' }}
              >
                <Bot size={30} />
              </div>
              <h2 style={{ margin: '0 0 8px', fontSize: '1.15rem', color: 'var(--color-primary)' }}>
                {t('chatTitle')}
              </h2>
              <p style={{ margin: '0 0 18px', fontSize: '0.92rem', color: 'var(--color-text-secondary)' }}>
                {t('chatQuickTitle')}
              </p>
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 8 }}>
                {quickPrompts.map((qp, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="btn btn-outline btn-sm"
                    style={{ borderRadius: 999, whiteSpace: 'normal', textAlign: 'left' }}
                    onClick={() => sendMessage(qp)}
                  >
                    {qp}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <div
              key={m.id}
              className={`chat-bubble ${m.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-bot'}`}
            >
              <div>{m.content}</div>
              {m.role === 'assistant' && (
                <div style={{ marginTop: 8, display: 'flex', gap: 6 }}>
                  {speakingId === m.id ? (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      style={{ padding: '4px 10px', fontSize: '0.76rem' }}
                      onClick={stopSpeaking}
                    >
                      <Square size={12} />
                      <span>{t('voiceStop')}</span>
                    </button>
                  ) : (
                    <button
                      type="button"
                      className="btn btn-ghost btn-sm"
                      style={{ padding: '4px 10px', fontSize: '0.76rem', color: 'var(--color-primary)' }}
                      onClick={() => speakText(m.content, m.id)}
                    >
                      <Volume2 size={13} />
                      <span>{t('voiceReadAloud')}</span>
                    </button>
                  )}
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    style={{ padding: '4px 8px', fontSize: '0.76rem', color: 'var(--color-text-muted)' }}
                    onClick={() => speakText(m.content, m.id)}
                    title="Repeat answer"
                  >
                    <RotateCcw size={12} />
                    <span>{language === 'en' ? 'Repeat' : 'दोहराएं'}</span>
                  </button>
                </div>
              )}
              {m.role === 'assistant' && m.sources?.length > 0 && (
                <div style={{ marginTop: 8, paddingTop: 6, borderTop: '1px solid var(--color-border)', display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {m.sources.slice(0, 4).map((src, si) => (
                    <span key={si} className="badge badge-neutral" style={{ fontSize: '0.72rem' }} title={src.reference}>
                      Source: {src.title}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="chat-bubble chat-bubble-bot" style={{ width: '58%' }}>
              <div className="skeleton" style={{ height: 12, width: '90%', marginBottom: 8 }} />
              <div className="skeleton" style={{ height: 12, width: '65%' }} />
            </div>
          )}

          {error && <div className="alert alert-danger">{error}</div>}
          <div ref={endRef} />
        </div>

        <form
          className="chat-composer"
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
        >
          <button
            type="button"
            className={`btn btn-sm ${listening ? 'btn-danger' : 'btn-secondary'}`}
            style={{
              height: 44,
              padding: '0 14px',
              borderRadius: 12,
              flexShrink: 0,
              boxShadow: listening ? '0 0 0 4px rgba(220,38,38,0.2)' : 'none',
            }}
            onClick={toggleVoiceInput}
            aria-label={listening ? t('voiceListening') : t('voiceListen')}
            title={listening ? t('voiceListening') : t('voiceListen')}
          >
            {listening ? <MicOff size={18} /> : <Mic size={18} />}
            <span style={{ display: 'none' }}>{listening ? t('voiceListening') : t('voiceListen')}</span>
          </button>

          <input
            type="text"
            className="input"
            style={{ flex: 1, minWidth: 0 }}
            placeholder={listening ? t('voiceListening') : t('chatPlaceholder')}
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />

          <button
            type="submit"
            className="btn btn-primary"
            style={{ height: 44, padding: '0 18px', flexShrink: 0 }}
            disabled={loading || !input.trim()}
          >
            <Send size={17} />
            <span className="sr-only">{t('chatSend')}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
