/**
 * KRISHI DOCTOR — Native Capacitor Bridge, Image Compression & Offline Storage
 *
 * Works seamlessly on BOTH Android (Capacitor native plugins) and standard Web browsers.
 * Never fabricates AI disease results while offline.
 */

import { Capacitor } from '@capacitor/core';
import { App as CapApp } from '@capacitor/app';
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera';
import { Network } from '@capacitor/network';
import { Preferences } from '@capacitor/preferences';
import { SplashScreen } from '@capacitor/splash-screen';
import { StatusBar, Style } from '@capacitor/status-bar';
import { PushNotifications } from '@capacitor/push-notifications';

export const isNativeAndroid = () =>
  Capacitor.isNativePlatform() && Capacitor.getPlatform() === 'android';

export const isNativeApp = () => Capacitor.isNativePlatform();

// ============================================================
// SECURE / PERSISTENT PREFERENCE STORAGE
// ============================================================

export async function setPref(key, value) {
  const raw = typeof value === 'string' ? value : JSON.stringify(value);
  try {
    if (isNativeApp()) {
      await Preferences.set({ key, value: raw });
    }
  } catch {
    // ignore native error
  }
  try {
    localStorage.setItem(key, raw);
  } catch {
    // ignore storage quota errors
  }
}

export async function getPref(key) {
  try {
    if (isNativeApp()) {
      const res = await Preferences.get({ key });
      if (res?.value != null) return res.value;
    }
  } catch {
    // fallback
  }
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

export async function removePref(key) {
  try {
    if (isNativeApp()) {
      await Preferences.remove({ key });
    }
  } catch {
    // ignore
  }
  try {
    localStorage.removeItem(key);
  } catch {
    // ignore
  }
}

// ============================================================
// OFFLINE CACHE & PENDING ACTION QUEUE (NO FAKE AI RESULTS)
// ============================================================

const CACHE_PREFIX = 'kd_cache_';
const QUEUE_KEY = 'kd_pending_queue';

export async function cacheData(key, data) {
  await setPref(`${CACHE_PREFIX}${key}`, {
    cachedAt: new Date().toISOString(),
    data,
  });
}

export async function readCachedData(key) {
  const raw = await getPref(`${CACHE_PREFIX}${key}`);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export async function getPendingQueue() {
  const raw = await getPref(QUEUE_KEY);
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export async function enqueuePendingAction(action) {
  const queue = await getPendingQueue();
  queue.push({ id: `q-${Date.now()}`, createdAt: new Date().toISOString(), ...action });
  await setPref(QUEUE_KEY, queue.slice(-20));
}

export async function removePendingAction(id) {
  const queue = await getPendingQueue();
  await setPref(
    QUEUE_KEY,
    queue.filter((item) => item.id !== id)
  );
}

// ============================================================
// IMAGE COMPRESSION BEFORE UPLOAD (FAST FOR RURAL 2G/3G)
// ============================================================

export function compressImageFile(file, { maxSide = 1280, quality = 0.82 } = {}) {
  return new Promise((resolve) => {
    if (!file || !file.type?.startsWith('image/')) {
      resolve(file);
      return;
    }
    const reader = new FileReader();
    reader.onload = (ev) => {
      const img = new Image();
      img.onload = () => {
        let { width, height } = img;
        if (Math.max(width, height) > maxSide) {
          const ratio = maxSide / Math.max(width, height);
          width = Math.round(width * ratio);
          height = Math.round(height * ratio);
        }
        const canvas = document.createElement('canvas');
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, width, height);
        canvas.toBlob(
          (blob) => {
            if (!blob || blob.size >= file.size) {
              resolve(file);
              return;
            }
            const name = (file.name || 'leaf.jpg').replace(/\.[^.]+$/, '.jpg');
            resolve(new File([blob], name, { type: 'image/jpeg' }));
          },
          'image/jpeg',
          quality
        );
      };
      img.onerror = () => resolve(file);
      img.src = ev.target.result;
    };
    reader.onerror = () => resolve(file);
    reader.readAsDataURL(file);
  });
}

// ============================================================
// NATIVE ANDROID CAMERA / GALLERY CAPTURE
// ============================================================

export async function captureNativePhoto(source = 'camera') {
  if (!isNativeApp()) return null;
  const perms = await Camera.requestPermissions({ permissions: ['camera', 'photos'] });
  if (source === 'camera' && perms.camera === 'denied') {
    throw new Error('Camera permission denied. Please enable it in Android Settings.');
  }
  const photo = await Camera.getPhoto({
    quality: 85,
    allowEditing: false,
    resultType: CameraResultType.DataUrl,
    source: source === 'camera' ? CameraSource.Camera : CameraSource.Photos,
    width: 1280,
    correctOrientation: true,
  });
  if (!photo?.dataUrl) return null;
  const res = await fetch(photo.dataUrl);
  const blob = await res.blob();
  return new File([blob], `krishi-leaf-${Date.now()}.jpg`, { type: 'image/jpeg' });
}

// ============================================================
// NETWORK CONNECTIVITY
// ============================================================

export async function getIsOnline() {
  if (isNativeApp()) {
    try {
      const status = await Network.getStatus();
      return Boolean(status.connected);
    } catch {
      return navigator.onLine;
    }
  }
  return navigator.onLine;
}

export function subscribeNetwork(callback) {
  let capHandle = null;
  if (isNativeApp()) {
    Network.addListener('networkStatusChange', (status) => {
      callback(Boolean(status.connected));
    })
      .then((h) => {
        capHandle = h;
      })
      .catch(() => {});
  }
  const onOnline = () => callback(true);
  const onOffline = () => callback(false);
  window.addEventListener('online', onOnline);
  window.addEventListener('offline', onOffline);

  return () => {
    window.removeEventListener('online', onOnline);
    window.removeEventListener('offline', onOffline);
    if (capHandle) capHandle.remove();
  };
}

// ============================================================
// NATIVE SHELL LIFECYCLE + BACK BUTTON + FCM PUSH REGISTRATION
// ============================================================

export async function initNativeShell({ navigate, onResume, onPushToken }) {
  if (!isNativeApp()) return () => {};

  try {
    await StatusBar.setStyle({ style: Style.Light });
  } catch {
    // ignore on unsupported WebView
  }

  try {
    await SplashScreen.hide();
  } catch {
    // ignore
  }
  setTimeout(() => {
    try {
      SplashScreen.hide().catch(() => {});
    } catch {
      // ignore
    }
  }, 800);

  let backHandle = null;
  let resumeHandle = null;
  try {
    backHandle = await CapApp.addListener('backButton', ({ canGoBack }) => {
      const path = window.location.pathname;
      if (canGoBack && path !== '/') {
        window.history.back();
      } else if (path !== '/') {
        navigate('/');
      } else {
        CapApp.exitApp();
      }
    });
  } catch {
    // ignore
  }

  try {
    resumeHandle = await CapApp.addListener('appStateChange', ({ isActive }) => {
      if (isActive && typeof onResume === 'function') {
        onResume();
      }
    });
  } catch {
    // ignore
  }

  // Only request/register FCM Push Notifications when Firebase google-services.json
  // is compiled into the Android app. Calling PushNotifications.register() without
  // Firebase initialized causes a native crash right after clicking "Allow".
  const pushConfigured = (() => {
    try {
      return Boolean(window.KrishiNativeBridge?.isPushConfigured?.());
    } catch {
      return false;
    }
  })();

  if (pushConfigured) {
    try {
      PushNotifications.addListener('registration', (token) => {
        if (token?.value && typeof onPushToken === 'function') {
          onPushToken(token.value);
        }
      });
      PushNotifications.addListener('registrationError', () => {
        // Ignore gracefully instead of crashing
      });

      const perm = await PushNotifications.checkPermissions();
      let receive = perm.receive;
      if (receive === 'prompt') {
        const req = await PushNotifications.requestPermissions();
        receive = req.receive;
      }
      if (receive === 'granted') {
        await PushNotifications.register();
      }
    } catch {
      // Gracefully skip on any push error
    }
  }

  return () => {
    try { backHandle?.remove?.(); } catch {}
    try { resumeHandle?.remove?.(); } catch {}
  };
}
