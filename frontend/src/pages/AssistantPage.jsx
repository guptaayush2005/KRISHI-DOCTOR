import { useEffect, useMemo, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import {
  AlertCircle,
  Bot,
  Mic,
  MicOff,
  Pause,
  Play,
  PlusCircle,
  RotateCcw,
  Send,
  Sparkles,
  Square,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { api } from '../services/api';
import {
  createBrowserRecognizer,
  getVoiceCompatibility,
  isBrowserSttAvailable,
  isBrowserTtsAvailable,
  pauseSpeech,
  resumeSpeech,
  speakWithProvider,
  stopAllSpeech,
} from '../services/voiceService';
import { useLanguage } from '../context/LanguageContext';

const SESSION_KEY = 'krishi_doctor_chat_session';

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
  const [interimText, setInterimText] = useState('');
  const [transcriptPreview, setTranscriptPreview] = useState('');
  const [loading, setLoading] = useState(false);
  const [engineLabel, setEngineLabel] = useState('');
  const [listening, setListening] = useState(false);
  const [speakingId, setSpeakingId] = useState(null);
  const [isPaused, setIsPaused] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [muted, setMuted] = useState(false);
  const [speechRate, setSpeechRate] = useState(0.95);
  const [error, setError] = useState('');
  const [voiceNote, setVoiceNote] = useState('');

  const voiceInfo = useMemo(() => getVoiceCompatibility(language), [language]);
  const isHindiLike = language === 'hi' || language === 'bho';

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
      stopAllSpeech();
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
    stopAllSpeech();
    setSpeakingId(null);
    setIsPaused(false);
  };

  const speakText = (text, id = 'latest') => {
    setVoiceNote('');
    if (muted) return;
    if (!isBrowserTtsAvailable()) {
      setVoiceNote(t('voiceNoTts'));
      return;
    }

    const result = speakWithProvider({
      text,
      langCode: language,
      rate: speechRate,
      muted,
      onStart: () => {
        setSpeakingId(id);
        setIsPaused(false);
      },
      onEnd: () => {
        setSpeakingId(null);
        setIsPaused(false);
      },
      onError: () => {
        setSpeakingId(null);
        setIsPaused(false);
      },
    });

    if (result.usedFallback) {
      setVoiceNote(
        isHindiLike
          ? `वॉइस सूचना: "${language}" के लिए नेटिव ब्राउज़र वॉइस उपलब्ध न होने पर ${result.locale || 'hi-IN'} फ़ॉलबैक उपयोग हो रहा है।`
          : `Voice notice: native "${language}" voice unavailable in this browser; using ${result.locale || 'fallback'} voice.`
      );
    }
  };

  const togglePause = () => {
    if (!speakingId) return;
    if (isPaused) {
      resumeSpeech();
      setIsPaused(false);
    } else {
      pauseSpeech();
      setIsPaused(true);
    }
  };

  const sendMessage = async (textToSend) => {
    const clean = (textToSend ?? input).trim();
    if (!clean || loading) return;
    setError('');
    setInput('');
    setTranscriptPreview('');
    setInterimText('');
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
      if (autoSpeak && !muted) {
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
    setTranscriptPreview('');
    setInterimText('');
    setError('');
  };

  const startVoiceInput = () => {
    if (!isBrowserSttAvailable()) {
      setError(
        isHindiLike
          ? 'इस ब्राउज़र में वॉइस टाइपिंग समर्थित नहीं है। कृपया Chrome या Edge का उपयोग करें।'
          : 'Speech-to-text is not supported in this browser. Try Chrome or Edge on Android/Desktop.'
      );
      return;
    }
    stopSpeaking();
    setError('');
    setVoiceNote(voiceInfo.stt === 'fallback' || voiceInfo.stt === 'limited' ? voiceInfo.note : '');
    setInterimText('');

    const recognition = createBrowserRecognizer({
      langCode: language,
      interimResults: true,
      onInterim: (txt) => setInterimText(txt),
      onFinal: (txt) => {
        setInterimText('');
        setTranscriptPreview((prev) => (prev ? `${prev} ${txt}` : txt));
        setInput((prev) => (prev ? `${prev} ${txt}` : txt));
      },
      onError: (errCode) => {
        setListening(false);
        setInterimText('');
        if (errCode === 'not-allowed') {
          setError(
            isHindiLike
              ? 'माइक्रोफ़ोन की अनुमति नहीं मिली। कृपया ब्राउज़र/ऐप सेटिंग में Mic Allow करें।'
              : 'Microphone permission denied. Please allow microphone access in your browser/app settings.'
          );
        } else if (errCode !== 'aborted' && errCode !== 'no-speech') {
          setError(
            isHindiLike
              ? `आवाज़ पहचान में समस्या (${errCode})। कृपया फिर से बोलें या टाइप करें।`
              : `Speech recognition error (${errCode}). Please retry or type your question.`
          );
        }
      },
      onEnd: () => {
        setListening(false);
        setInterimText('');
      },
    });

    if (!recognition) return;
    recognitionRef.current = recognition;
    setListening(true);
    try {
      recognition.start();
    } catch {
      setListening(false);
    }
  };

  const toggleVoiceInput = () => {
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    startVoiceInput();
  };

  return (
    <div className="container section" style={{ maxWidth: 940, paddingTop: 24, paddingBottom: 24 }}>
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: 10,
          marginBottom: 12,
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
          <span
            className={`badge ${voiceInfo.stt === 'supported' ? 'badge-healthy' : voiceInfo.stt === 'fallback' || voiceInfo.stt === 'limited' ? 'badge-warning' : 'badge-info'}`}
            title={voiceInfo.note}
          >
            <Mic size={12} />
            <span>
              Voice: {voiceInfo.locale} ({voiceInfo.stt.replace('_', ' ')})
            </span>
          </span>

          <label htmlFor="voice-speed-select" className="sr-only">Speech speed</label>
          <select
            id="voice-speed-select"
            className="select"
            style={{ width: 'auto', minHeight: 34, padding: '4px 10px', fontSize: '0.8rem' }}
            value={speechRate}
            onChange={(e) => setSpeechRate(Number(e.target.value))}
            aria-label="Speech playback speed"
          >
            <option value={0.75}>0.75× Slow</option>
            <option value={0.95}>1.0× Normal</option>
            <option value={1.2}>1.2× Fast</option>
          </select>

          <button
            type="button"
            className={`btn btn-sm ${autoSpeak && !muted ? 'btn-secondary' : 'btn-outline'}`}
            onClick={() => {
              if (autoSpeak) stopSpeaking();
              setAutoSpeak((v) => !v);
            }}
            aria-pressed={autoSpeak}
          >
            {autoSpeak && !muted ? <Volume2 size={15} /> : <VolumeX size={15} />}
            <span>{t('voiceAutoSpeak')}</span>
          </button>

          <button
            type="button"
            className={`btn btn-sm ${muted ? 'btn-danger' : 'btn-outline'}`}
            onClick={() => {
              if (!muted) stopSpeaking();
              setMuted((v) => !v);
            }}
            aria-label={muted ? 'Unmute voice assistant' : 'Mute voice assistant'}
            title={muted ? 'Unmute' : 'Mute'}
          >
            {muted ? <VolumeX size={15} /> : <Volume2 size={15} />}
            <span>{muted ? (isHindiLike ? 'म्यूट' : 'Muted') : (isHindiLike ? 'आवाज़ चालू' : 'Sound On')}</span>
          </button>

          {speakingId && (
            <>
              <button type="button" className="btn btn-outline btn-sm" onClick={togglePause}>
                {isPaused ? <Play size={14} /> : <Pause size={14} />}
                <span>{isPaused ? (isHindiLike ? 'जारी रखें' : 'Resume') : (isHindiLike ? 'रोकें' : 'Pause')}</span>
              </button>
              <button type="button" className="btn btn-danger btn-sm" onClick={stopSpeaking}>
                <Square size={14} />
                <span>{t('voiceStop')}</span>
              </button>
            </>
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

      {(voiceInfo.stt === 'fallback' || voiceInfo.stt === 'limited') && (
        <div className="alert alert-warning" style={{ marginBottom: 12, padding: '8px 14px', fontSize: '0.84rem' }}>
          <AlertCircle size={16} style={{ flexShrink: 0 }} />
          <span>{voiceInfo.note}</span>
        </div>
      )}

      {voiceNote && (
        <div className="alert alert-info" style={{ marginBottom: 12, padding: '8px 14px', fontSize: '0.84rem' }}>
          {voiceNote}
        </div>
      )}

      <div className="chat-shell">
        <div className="chat-messages">
          {messages.length === 0 && (
            <div style={{ margin: 'auto', maxWidth: 580, textAlign: 'center', padding: '16px 8px' }}>
              <div
                className="icon-box icon-box-green"
                style={{ width: 62, height: 62, borderRadius: 20, margin: '0 auto 14px' }}
              >
                <Bot size={32} />
              </div>
              <h2 style={{ margin: '0 0 8px', fontSize: '1.2rem', color: 'var(--color-primary)' }}>
                {isHindiLike ? 'AI किसान वॉइस सहायक' : 'AI Kisan Voice Assistant'}
              </h2>
              <p style={{ margin: '0 0 18px', fontSize: '0.94rem', color: 'var(--color-text-secondary)' }}>
                {isHindiLike
                  ? 'बोलकर (Mic दबाकर) या लिखकर अपनी फसल की समस्या पूछें — प्रमाणित कृषि स्रोतों से जवाब पाएं।'
                  : 'Ask your farming question by speaking (tap Mic) or typing — grounded in verified agricultural sources.'}
              </p>
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 8 }}>
                {quickPrompts.map((qp, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="btn btn-outline btn-sm"
                    style={{ borderRadius: 999, whiteSpace: 'normal', textAlign: 'left', minHeight: 40 }}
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
                <div style={{ marginTop: 8, display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {speakingId === m.id ? (
                    <>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        style={{ padding: '4px 10px', fontSize: '0.76rem' }}
                        onClick={togglePause}
                      >
                        {isPaused ? <Play size={12} /> : <Pause size={12} />}
                        <span>{isPaused ? (isHindiLike ? 'आगे सुनें' : 'Resume') : (isHindiLike ? 'विराम' : 'Pause')}</span>
                      </button>
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        style={{ padding: '4px 10px', fontSize: '0.76rem' }}
                        onClick={stopSpeaking}
                      >
                        <Square size={12} />
                        <span>{t('voiceStop')}</span>
                      </button>
                    </>
                  ) : (
                    <button
                      type="button"
                      className="btn btn-ghost btn-sm"
                      style={{ padding: '4px 10px', fontSize: '0.76rem', color: 'var(--color-primary)' }}
                      onClick={() => speakText(m.content, m.id)}
                      disabled={muted}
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
                    disabled={muted}
                  >
                    <RotateCcw size={12} />
                    <span>{isHindiLike ? 'दोहराएं' : 'Repeat'}</span>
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

          {error && (
            <div className="alert alert-danger" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
              <span>{error}</span>
              <button type="button" className="btn btn-outline btn-sm" onClick={startVoiceInput}>
                <RotateCcw size={13} />
                <span>{isHindiLike ? 'दोबारा बोलें' : 'Retry Mic'}</span>
              </button>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {(listening || interimText || transcriptPreview) && (
          <div
            style={{
              padding: '8px 14px',
              background: listening ? 'var(--color-danger-soft)' : 'var(--color-primary-soft)',
              borderTop: '1px solid var(--color-border)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 10,
              flexWrap: 'wrap',
              fontSize: '0.85rem',
            }}
            aria-live="polite"
          >
            <span>
              {listening ? (
                <>
                  <strong>{isHindiLike ? 'सुन रहे हैं...' : 'Listening...'}</strong>{' '}
                  {interimText && <em>“{interimText}”</em>}
                </>
              ) : (
                <>
                  <strong>{isHindiLike ? 'आवाज़ से लिखा गया:' : 'Transcript ready (edit below before sending):'}</strong>{' '}
                  {transcriptPreview}
                </>
              )}
            </span>
            {!listening && (
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                style={{ padding: '2px 8px', fontSize: '0.78rem' }}
                onClick={startVoiceInput}
              >
                <RotateCcw size={12} />
                <span>{isHindiLike ? 'फिर सुनें' : 'Re-record'}</span>
              </button>
            )}
          </div>
        )}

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
              height: 48,
              width: 48,
              padding: 0,
              borderRadius: 14,
              flexShrink: 0,
              boxShadow: listening ? '0 0 0 4px rgba(220,38,38,0.2)' : 'none',
            }}
            onClick={toggleVoiceInput}
            aria-label={listening ? t('voiceListening') : t('voiceListen')}
            aria-pressed={listening}
            title={listening ? t('voiceListening') : t('voiceListen')}
          >
            {listening ? <MicOff size={20} /> : <Mic size={20} />}
          </button>

          <label htmlFor="assistant-chat-input" className="sr-only">
            Ask a farming question
          </label>
          <input
            id="assistant-chat-input"
            name="assistant_message"
            type="text"
            className="input"
            style={{ flex: 1, minWidth: 0, minHeight: 48 }}
            placeholder={listening ? t('voiceListening') : t('chatPlaceholder')}
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />

          <button
            type="submit"
            className="btn btn-primary"
            style={{ height: 48, padding: '0 20px', flexShrink: 0 }}
            disabled={loading || !input.trim()}
            aria-label={t('chatSend')}
          >
            <Send size={18} />
            <span className="sr-only">{t('chatSend')}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
