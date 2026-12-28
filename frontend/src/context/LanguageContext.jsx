import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { CORE_TRANSLATIONS, SUPPORTED_LANGUAGES } from '../i18n/translations';
import { REGIONAL_TRANSLATIONS } from '../i18n/regional';
import { GLOBAL_TRANSLATIONS } from '../i18n/global_langs';

const STORAGE_KEY = 'krishi_doctor_lang';

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved && SUPPORTED_LANGUAGES.some((l) => l.code === saved)) {
        return saved;
      }
    } catch {
      // ignore
    }
    return 'hi';
  });

  useEffect(() => {
    const isRtl = language === 'ar' || language === 'ur';
    document.documentElement.lang = language;
    document.documentElement.dir = isRtl ? 'rtl' : 'ltr';
    try {
      localStorage.setItem(STORAGE_KEY, language);
    } catch {
      // ignore
    }
  }, [language]);

  const setLanguage = (code) => {
    if (SUPPORTED_LANGUAGES.some((l) => l.code === code)) {
      setLanguageState(code);
    }
  };

  const t = useMemo(() => {
    const regional = REGIONAL_TRANSLATIONS[language] || {};
    const globalLang = GLOBAL_TRANSLATIONS[language] || {};
    const primary = CORE_TRANSLATIONS[language] || (language === 'bho' ? CORE_TRANSLATIONS.hi : CORE_TRANSLATIONS.en);
    const fallback = CORE_TRANSLATIONS.en;
    return (key) => globalLang[key] ?? regional[key] ?? primary[key] ?? CORE_TRANSLATIONS.hi[key] ?? fallback[key] ?? key;
  }, [language]);

  const value = useMemo(
    () => ({
      language,
      setLanguage,
      languages: SUPPORTED_LANGUAGES,
      t,
    }),
    [language, t]
  );

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider');
  return ctx;
}
