import { BrowserRouter, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { lazy, Suspense, useEffect, useRef } from 'react';
import { LanguageProvider, useLanguage } from './context/LanguageContext';
import { AuthProvider, useAuth } from './context/AuthContext';
import Navbar from './components/Navbar';
import BottomNav from './components/BottomNav';
import Footer from './components/Footer';
import OfflineBanner from './components/OfflineBanner';
import ErrorBoundary from './components/ErrorBoundary';
import { initNativeShell } from './utils/mobile';
import { api } from './services/api';

// Code-split routes for faster initial load on mobile/2G/3G networks
const HomePage = lazy(() => import('./pages/HomePage'));
const ScanPage = lazy(() => import('./pages/ScanPage'));
const ResultPage = lazy(() => import('./pages/ResultPage'));
const AssistantPage = lazy(() => import('./pages/AssistantPage'));
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const AuthPage = lazy(() => import('./pages/AuthPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));
const ComparePage = lazy(() => import('./pages/ComparePage'));
const AdminPage = lazy(() => import('./pages/AdminPage'));
const MonitoringPage = lazy(() => import('./pages/MonitoringPage'));
const IntelligencePage = lazy(() => import('./pages/IntelligencePage'));
const SchemesPage = lazy(() => import('./pages/SchemesPage'));
const CommunityPage = lazy(() => import('./pages/CommunityPage'));
const EcosystemPage = lazy(() => import('./pages/EcosystemPage'));
const NearbyStoresPage = lazy(() => import('./pages/NearbyStoresPage'));
const TransparencyPage = lazy(() => import('./pages/TransparencyPage'));
const GlobalCropsPage = lazy(() => import('./pages/GlobalCropsPage'));
const FruitsVegetablesPage = lazy(() => import('./pages/FruitsVegetablesPage'));
const PestScannerPage = lazy(() => import('./pages/PestScannerPage'));
const PestLibraryPage = lazy(() => import('./pages/PestLibraryPage'));
const NutrientsPage = lazy(() => import('./pages/NutrientsPage'));
const UnifiedScannerPage = lazy(() => import('./pages/UnifiedScannerPage'));
const ExpertAuthPage = lazy(() => import('./pages/ExpertAuthPage'));
const ExpertDashboardPage = lazy(() => import('./pages/ExpertDashboardPage'));
const LiveConsultPage = lazy(() => import('./pages/LiveConsultPage'));
const ChatRoomPage = lazy(() => import('./pages/ChatRoomPage'));
const GovtHelpCenterPage = lazy(() => import('./pages/GovtHelpCenterPage'));
const MandiAndSchemesPage = lazy(() => import('./pages/MandiAndSchemesPage'));
const RadarAndSprayPage = lazy(() => import('./pages/RadarAndSprayPage'));
const PartnersPage = lazy(() => import('./pages/PartnersPage'));
const AboutPage = lazy(() => import('./pages/InfoPages').then((m) => ({ default: m.AboutPage })));
const ContactPage = lazy(() => import('./pages/InfoPages').then((m) => ({ default: m.ContactPage })));
const PrivacyPage = lazy(() => import('./pages/InfoPages').then((m) => ({ default: m.PrivacyPage })));
const TermsPage = lazy(() => import('./pages/InfoPages').then((m) => ({ default: m.TermsPage })));

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
}

function NativeBridge() {
  const navigate = useNavigate();
  const { verifySession } = useAuth();
  const { language } = useLanguage();
  const langRef = useRef(language);
  langRef.current = language;
  useEffect(() => {
    let cleanup = () => {};
    initNativeShell({
      navigate,
      onResume: () => verifySession(),
      onPushToken: (tok) => api.registerDeviceToken(tok, 'android', langRef.current).catch(() => {}),
    }).then((fn) => {
      cleanup = fn;
    });
    return () => cleanup();
  }, []);
  return null;
}

function PageFallback() {
  return (
    <div className="container section">
      <div className="skeleton" style={{ height: 32, width: '40%', marginBottom: 16 }} />
      <div className="skeleton" style={{ height: 220 }} />
    </div>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <ScrollToTop />
            <NativeBridge />
            <OfflineBanner />
            <Navbar />
            <main className="page-main">
              <Suspense fallback={<PageFallback />}>
                <Routes>
                  <Route path="/" element={<HomePage />} />
                  <Route path="/scan" element={<ScanPage />} />
                  <Route path="/monitoring" element={<MonitoringPage />} />
                  <Route path="/nearby-stores" element={<NearbyStoresPage />} />
                  <Route path="/farms" element={<Navigate to="/nearby-stores" replace />} />
                  <Route path="/crops" element={<GlobalCropsPage />} />
                  <Route path="/fruits-veg" element={<FruitsVegetablesPage />} />
                  <Route path="/pests" element={<PestScannerPage />} />
                  <Route path="/pest-library" element={<PestLibraryPage />} />
                  <Route path="/nutrients" element={<NutrientsPage />} />
                  <Route path="/unified-scan" element={<UnifiedScannerPage />} />
                  <Route path="/transparency" element={<TransparencyPage />} />
                  <Route path="/advisory" element={<IntelligencePage />} />
                  <Route path="/ecosystem" element={<EcosystemPage />} />
                  <Route path="/live-experts" element={<LiveConsultPage />} />
                  <Route path="/expert/auth" element={<ExpertAuthPage />} />
                  <Route path="/expert/dashboard" element={<ExpertDashboardPage />} />
                  <Route path="/chat/:id" element={<ChatRoomPage />} />
                  <Route path="/sahayata-kendra" element={<GovtHelpCenterPage />} />
                  <Route path="/mandi" element={<MandiAndSchemesPage />} />
                  <Route path="/radar" element={<RadarAndSprayPage />} />
                  <Route path="/partners" element={<PartnersPage />} />
                  <Route path="/schemes" element={<SchemesPage />} />
                  <Route path="/community" element={<CommunityPage />} />
                  <Route path="/results/:id" element={<ResultPage />} />
                  <Route path="/assistant" element={<AssistantPage />} />
                  <Route path="/dashboard" element={<DashboardPage />} />
                  <Route path="/compare" element={<ComparePage />} />
                  <Route path="/admin" element={<AdminPage />} />
                  <Route path="/auth" element={<AuthPage />} />
                  <Route path="/profile" element={<ProfilePage />} />
                  <Route path="/about" element={<AboutPage />} />
                  <Route path="/contact" element={<ContactPage />} />
                  <Route path="/privacy" element={<PrivacyPage />} />
                  <Route path="/terms" element={<TermsPage />} />
                  <Route path="*" element={<HomePage />} />
                </Routes>
              </Suspense>
            </main>
            <Footer />
            <BottomNav />
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </ErrorBoundary>
  );
}
