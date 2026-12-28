import { describe, expect, it, vi, beforeEach } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LanguageProvider } from '../context/LanguageContext';
import { AuthProvider } from '../context/AuthContext';
import Navbar from '../components/Navbar';
import HomePage from '../pages/HomePage';
import AssistantPage from '../pages/AssistantPage';
import {
  VOICE_COMPATIBILITY_MATRIX,
  cleanTextForSpeech,
  findBestTtsVoice,
  getVoiceCompatibility,
} from '../services/voiceService';
import { SUPPORTED_LANGUAGES } from '../i18n/translations';

function renderWithProviders(ui, initialRoute = '/') {
  return render(
    <LanguageProvider>
      <AuthProvider>
        <MemoryRouter initialEntries={[initialRoute]}>{ui}</MemoryRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}

describe('Multilingual & RTL support (17 languages)', () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.lang = 'hi';
    document.documentElement.dir = 'ltr';
  });

  it('includes Hindi, English, Bhojpuri, Assamese, Urdu, and Arabic', () => {
    const codes = SUPPORTED_LANGUAGES.map((l) => l.code);
    for (const c of ['hi', 'en', 'bho', 'bn', 'pa', 'mr', 'gu', 'ta', 'te', 'kn', 'ml', 'or', 'as', 'ur', 'es', 'fr', 'ar']) {
      expect(codes).toContain(c);
    }
    expect(codes.length).toBe(17);
  });

  it('switches document direction to RTL when Urdu or Arabic is selected', async () => {
    renderWithProviders(<Navbar />);
    const select = screen.getByLabelText(/select language/i);

    fireEvent.change(select, { target: { value: 'ur' } });
    await waitFor(() => {
      expect(document.documentElement.lang).toBe('ur');
      expect(document.documentElement.dir).toBe('rtl');
    });

    fireEvent.change(select, { target: { value: 'ar' } });
    await waitFor(() => {
      expect(document.documentElement.lang).toBe('ar');
      expect(document.documentElement.dir).toBe('rtl');
    });

    fireEvent.change(select, { target: { value: 'en' } });
    await waitFor(() => {
      expect(document.documentElement.lang).toBe('en');
      expect(document.documentElement.dir).toBe('ltr');
    });
  });

  it('renders farmer-friendly primary navigation links plus all restored utility tabs', () => {
    localStorage.setItem('krishi_doctor_lang', 'en');
    renderWithProviders(<Navbar />);
    expect(screen.getByRole('link', { name: /home/i })).toHaveAttribute('href', '/');
    expect(screen.getByRole('link', { name: /^scan$/i })).toHaveAttribute('href', '/scan');
    expect(screen.getByRole('link', { name: /^pests$/i })).toHaveAttribute('href', '/pests');
    expect(screen.getByRole('link', { name: /^nutrients$/i })).toHaveAttribute('href', '/nutrients');
    expect(screen.getByRole('link', { name: /^mandi$/i })).toHaveAttribute('href', '/mandi');
    expect(screen.getByRole('link', { name: /^schemes$/i })).toHaveAttribute('href', '/sahayata-kendra');
    expect(screen.getByRole('link', { name: /^stores$/i })).toHaveAttribute('href', '/nearby-stores');
    expect(screen.getByRole('link', { name: /^advisory$/i })).toHaveAttribute('href', '/advisory');
    expect(screen.getByRole('link', { name: /^community$/i })).toHaveAttribute('href', '/community');
    expect(screen.getByRole('link', { name: /^experts$/i })).toHaveAttribute('href', '/live-experts');
    expect(screen.getByRole('link', { name: /^ai$/i })).toHaveAttribute('href', '/assistant');
    expect(screen.getByRole('link', { name: /^history$/i })).toHaveAttribute('href', '/dashboard');
  });
});

describe('AI Kisan Voice Assistant compatibility & fallback logic', () => {
  it('honestly marks Bhojpuri as fallback and Assamese/Odia as limited', () => {
    expect(VOICE_COMPATIBILITY_MATRIX.bho.stt).toBe('fallback');
    expect(VOICE_COMPATIBILITY_MATRIX.as.stt).toBe('limited');
    expect(VOICE_COMPATIBILITY_MATRIX.or.stt).toBe('limited');
    expect(getVoiceCompatibility('ur').locale).toBe('ur-IN');
    expect(getVoiceCompatibility('hi').stt).toBe('supported');
  });

  it('falls back to Bengali voice when Assamese voice is missing', () => {
    const mockVoices = [
      { lang: 'en-US', name: 'English US' },
      { lang: 'bn-IN', name: 'Bengali India' },
    ];
    const match = findBestTtsVoice(mockVoices, 'as');
    expect(match.usedFallback).toBe(true);
    expect(match.voice?.lang).toBe('bn-IN');
  });

  it('strips markdown symbols before speaking', () => {
    expect(cleanTextForSpeech('**Spray** *neem* #oil • safe')).toBe('Spray neem oil safe');
  });

  it('renders AssistantPage with voice compatibility badge, speed selector, mute and error handling', async () => {
    global.fetch = vi.fn().mockRejectedValue(new Error('network down'));
    localStorage.setItem('krishi_doctor_lang', 'bho');
    renderWithProviders(<AssistantPage />, '/assistant');

    expect(screen.getByText(/Voice:\s*hi-IN\s*\(fallback\)/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/speech playback speed/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /mute voice assistant/i })).toBeInTheDocument();
  });

  it('shows API error cleanly when RAG and chat endpoints fail', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 503,
      headers: { get: () => null },
      json: async () => ({ detail: 'Assistant temporarily unavailable' }),
    });
    localStorage.setItem('krishi_doctor_lang', 'en');
    renderWithProviders(<AssistantPage />, '/assistant');

    const input = screen.getByLabelText(/ask a farming question/i);
    fireEvent.change(input, { target: { value: 'Tomato blight help' } });
    fireEvent.submit(input.closest('form'));

    await waitFor(() => {
      expect(screen.getByText(/assistant temporarily unavailable/i)).toBeInTheDocument();
    });
  });
});

describe('Dynamic Supported Crops on HomePage (no 3-crop hardcoding)', () => {
  it('renders all crops returned dynamically from /api/diseases', async () => {
    global.fetch = vi.fn().mockImplementation((url) => {
      if (String(url).includes('/api/diseases')) {
        return Promise.resolve({
          ok: true,
          json: async () => ({
            diseases: [
              { key: 'Tomato_Early_blight', crop_key: 'tomato', crop_name: 'Tomato', is_healthy: false },
              { key: 'Potato___Late_blight', crop_key: 'potato', crop_name: 'Potato', is_healthy: false },
              { key: 'Rice___Blast', crop_key: 'rice', crop_name: 'Rice', is_healthy: false },
              { key: 'Mango___Bacterial_canker', crop_key: 'mango', crop_name: 'Mango', is_healthy: false },
              { key: 'Banana___Black_sigatoka', crop_key: 'banana', crop_name: 'Banana', is_healthy: false },
              { key: 'Blueberry___healthy', crop_key: 'blueberry', crop_name: 'Blueberry', is_healthy: true },
            ],
          }),
        });
      }
      return Promise.resolve({ ok: true, json: async () => ({}) });
    });
    localStorage.setItem('krishi_doctor_lang', 'en');
    renderWithProviders(<HomePage />, '/');

    await waitFor(() => {
      expect(screen.getByText(/All 6 Crops Supported by Our Live AI Model/i)).toBeInTheDocument();
    });
    expect(screen.getByText('Rice')).toBeInTheDocument();
    expect(screen.getByText('Mango')).toBeInTheDocument();
    expect(screen.getByText('Banana')).toBeInTheDocument();
    expect(screen.getByText('Healthy Only')).toBeInTheDocument();
  });
});
