import { useEffect, useState } from 'react';
import { RefreshCw, Wifi, WifiOff } from 'lucide-react';
import { getIsOnline, getPendingQueue, removePendingAction, subscribeNetwork } from '../utils/mobile';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function OfflineBanner() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [online, setOnline] = useState(true);
  const [justRestored, setJustRestored] = useState(false);
  const [pendingCount, setPendingCount] = useState(0);
  const [syncing, setSyncing] = useState(false);

  const checkQueue = async () => {
    const q = await getPendingQueue();
    setPendingCount(q.length);
  };

  const syncPending = async () => {
    setSyncing(true);
    try {
      const q = await getPendingQueue();
      for (const item of q) {
        try {
          if (item.type === 'contact') {
            await api.contact(item.payload);
            await removePendingAction(item.id);
          } else if (item.type === 'save_scan') {
            await api.toggleSaveScan(item.payload.id, item.payload.is_saved);
            await removePendingAction(item.id);
          } else {
            await removePendingAction(item.id);
          }
        } catch {
          // keep in queue for manual retry
        }
      }
      await checkQueue();
    } finally {
      setSyncing(false);
    }
  };

  useEffect(() => {
    getIsOnline().then((v) => setOnline(v));
    checkQueue();
    const unsub = subscribeNetwork((isNowOnline) => {
      setOnline((prev) => {
        if (!prev && isNowOnline) {
          setJustRestored(true);
          syncPending();
          setTimeout(() => setJustRestored(false), 3500);
        }
        return isNowOnline;
      });
    });
    return unsub;
  }, []);

  if (online && !justRestored && pendingCount === 0) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="no-print"
      style={{
        background: !online ? '#7f1d1d' : '#14532d',
        color: '#fff',
        padding: '8px 14px',
        fontSize: '0.84rem',
        fontWeight: 600,
        display: 'flex',
        flexWrap: 'wrap',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 10,
      }}
    >
      {!online ? (
        <>
          <WifiOff size={15} />
          <span>
            {hi
              ? 'आप ऑफलाइन हैं — केवल सहेजी गई रिपोर्ट और गाइड उपलब्ध हैं। लाइव AI जांच के लिए इंटरनेट चालू करें।'
              : 'You are offline — showing saved reports & cached guidance only. Connect to run fresh AI scans.'}
          </span>
        </>
      ) : (
        <>
          <Wifi size={15} />
          <span>
            {justRestored
              ? hi ? 'इंटरनेट कनेक्शन वापस आ गया!' : 'Back online!'
              : hi ? `${pendingCount} लंबित कार्य सिंक होने को तैयार हैं।` : `${pendingCount} pending action(s) ready to sync.`}
          </span>
          {pendingCount > 0 && (
            <button
              type="button"
              onClick={syncPending}
              disabled={syncing}
              style={{
                border: '1px solid rgba(255,255,255,0.45)',
                background: 'rgba(255,255,255,0.16)',
                color: '#fff',
                borderRadius: 999,
                padding: '3px 10px',
                cursor: 'pointer',
                display: 'inline-flex',
                alignItems: 'center',
                gap: 5,
                fontSize: '0.78rem',
              }}
            >
              <RefreshCw size={12} />
              <span>{syncing ? 'Syncing...' : hi ? 'सिंक करें' : 'Sync Now'}</span>
            </button>
          )}
        </>
      )}
    </div>
  );
}
