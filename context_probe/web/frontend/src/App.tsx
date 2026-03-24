import { useState, useEffect, useCallback, createContext, useContext } from 'react';
import {
  Target, Gauge, Shield, ChevronRight,
  Play, Settings, FileText, BarChart3, Activity, AlertCircle,
  CheckCircle, Cpu, Database, Search,
  Copy, ExternalLink, RefreshCw, Globe, Menu, X
} from 'lucide-react';
import type { Provider, TestType, BoundaryResult, NeedleResult, TpsResult, StabilityResult, TestReport } from './types';
import { translations, type Language, type TranslationKey } from './i18n';

type Page = 'home' | 'test' | 'providers' | 'reports';

// ============================================
// I18N CONTEXT
// ============================================

interface I18nContextType {
  lang: Language;
  t: (key: TranslationKey) => string;
  toggleLang: () => void;
}

const I18nContext = createContext<I18nContextType | null>(null);

function useI18n() {
  const context = useContext(I18nContext);
  if (!context) throw new Error('useI18n must be used within I18nProvider');
  return context;
}

// ============================================
// TOP NAVIGATION
// ============================================

function TopNav({ currentPage, onNavigate }: { currentPage: Page; onNavigate: (page: Page) => void }) {
  const { t, lang, toggleLang } = useI18n();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { id: 'home' as Page, label: t('dashboard'), icon: BarChart3 },
    { id: 'test' as Page, label: t('runTest'), icon: Play },
    { id: 'reports' as Page, label: t('history'), icon: FileText },
    { id: 'providers' as Page, label: t('config'), icon: Settings },
  ];

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
              <Search className="w-5 h-5 text-white" />
            </div>
            <div className="hidden sm:block">
              <h1 className="text-lg font-bold text-gray-900">
                Context<span className="text-blue-600">Probe</span>
              </h1>
            </div>
          </div>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center gap-1">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentPage === item.id
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <item.icon size={16} />
                {item.label}
              </button>
            ))}
          </nav>

          {/* Right Actions */}
          <div className="flex items-center gap-2">
            <button
              onClick={toggleLang}
              className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-50 rounded-lg transition-colors"
            >
              <Globe size={16} />
              <span className="hidden sm:inline">{lang === 'en' ? '中文' : 'EN'}</span>
            </button>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-50 rounded-lg"
            >
              {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>

        {/* Mobile Nav */}
        {mobileMenuOpen && (
          <nav className="md:hidden py-4 border-t border-gray-100">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => {
                  onNavigate(item.id);
                  setMobileMenuOpen(false);
                }}
                className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors ${
                  currentPage === item.id
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                <item.icon size={18} />
                {item.label}
              </button>
            ))}
          </nav>
        )}
      </div>
    </header>
  );
}

// ============================================
// HOME PAGE
// ============================================

function HomePage({ onNavigate }: { onNavigate: (page: Page) => void }) {
  const { t } = useI18n();

  const testTypes = [
    {
      id: 'boundary',
      icon: Target,
      title: t('boundaryTest'),
      desc: t('boundaryDesc'),
      color: 'blue',
      gradient: 'from-blue-500 to-cyan-500',
    },
    {
      id: 'needle',
      icon: Search,
      title: t('haystackTest'),
      desc: t('haystackDesc'),
      color: 'purple',
      gradient: 'from-purple-500 to-pink-500',
    },
    {
      id: 'tps',
      icon: Gauge,
      title: t('tpsPerformance'),
      desc: t('tpsDesc'),
      color: 'green',
      gradient: 'from-green-500 to-emerald-500',
    },
    {
      id: 'stability',
      icon: Shield,
      title: t('stabilityTest'),
      desc: t('stabilityDesc'),
      color: 'orange',
      gradient: 'from-orange-500 to-amber-500',
    },
  ];

  return (
    <div className="fade-in">
      {/* Hero Section */}
      <div className="bg-gradient-to-br from-blue-600 via-blue-700 to-purple-700 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <div className="max-w-3xl">
            <div className="flex items-center gap-2 mb-4">
              <span className="px-3 py-1 bg-white/10 rounded-full text-sm font-medium backdrop-blur-sm">
                {t('version')}
              </span>
              <span className="px-3 py-1 bg-green-500/20 text-green-300 rounded-full text-sm font-medium">
                {t('productionReady')}
              </span>
            </div>

            <h1 className="text-4xl sm:text-5xl font-bold mb-6 leading-tight">
              {t('heroTitle1')}
              <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-300 to-white">
                {t('heroTitle2')}
              </span>
            </h1>

            <p className="text-lg text-blue-100 mb-8 leading-relaxed">
              {t('heroDesc')}
            </p>

            <div className="flex flex-wrap gap-4">
              <button
                onClick={() => onNavigate('test')}
                className="btn bg-white text-blue-700 hover:bg-blue-50 px-6 py-3 text-base font-semibold shadow-lg"
              >
                <Play size={18} />
                {t('startTesting')}
              </button>
              <button
                onClick={() => onNavigate('reports')}
                className="btn bg-white/10 text-white hover:bg-white/20 px-6 py-3 text-base font-semibold backdrop-blur-sm"
              >
                <FileText size={18} />
                {t('viewReports')}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Test Types Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {testTypes.map((test) => (
            <button
              key={test.id}
              onClick={() => onNavigate('test')}
              className="card p-6 text-left group hover:scale-[1.02] transition-transform"
            >
              <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${test.gradient} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                <test.icon className="w-6 h-6 text-white" />
              </div>
              <h3 className="text-base font-semibold text-gray-900 mb-2">{test.title}</h3>
              <p className="text-sm text-gray-500 leading-relaxed">{test.desc}</p>
              <div className="mt-4 flex items-center text-sm text-blue-600 font-medium">
                {t('runTestBtn')}
                <ChevronRight size={16} className="group-hover:translate-x-1 transition-transform" />
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Stats Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { label: t('testsAvailable'), value: '4', icon: Activity },
            { label: t('providersSupported'), value: '4+', icon: Database },
            { label: t('apiCompatible'), value: 'OpenAI', icon: Cpu },
            { label: t('accuracy'), value: t('binarySearch'), icon: Target },
          ].map((stat, i) => (
            <div key={i} className="text-center">
              <stat.icon className="w-8 h-8 text-gray-400 mx-auto mb-3" />
              <div className="stat-value">{stat.value}</div>
              <div className="stat-label">{stat.label}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Features Section */}
      <div className="bg-gray-50 border-t border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <h2 className="text-2xl font-bold text-gray-900 text-center mb-12">
            {t('heroDesc').split('.')[0]}
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-14 h-14 bg-blue-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <Target className="w-7 h-7 text-blue-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{t('boundaryTest')}</h3>
              <p className="text-gray-500">{t('boundaryDesc')}</p>
            </div>
            <div className="text-center">
              <div className="w-14 h-14 bg-purple-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <Search className="w-7 h-7 text-purple-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{t('haystackTest')}</h3>
              <p className="text-gray-500">{t('haystackDesc')}</p>
            </div>
            <div className="text-center">
              <div className="w-14 h-14 bg-green-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <Gauge className="w-7 h-7 text-green-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{t('tpsPerformance')}</h3>
              <p className="text-gray-500">{t('tpsDesc')}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ============================================
// TEST PAGE
// ============================================

function TestPage() {
  const { t } = useI18n();
  const [provider, setProvider] = useState<Provider>({
    name: '',
    type: 'openai',
    base_url: '',
    model: '',
    api_key: '',
  });
  const [tests, setTests] = useState<TestType[]>(['boundary']);
  const [params, setParams] = useState({
    min_chars: 10000,
    max_chars: 500000,
    tolerance: 5000,
  });
  const [result, setResult] = useState<BoundaryResult | NeedleResult | TpsResult | StabilityResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [logs, setLogs] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  const addLog = useCallback((message: string) => {
    setLogs(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  }, []);

  const handleTest = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    setLogs([]);

    const providerData = {
      name: provider.name || provider.model,
      type: provider.type,
      base_url: provider.base_url,
      model: provider.model,
      api_key: provider.api_key || undefined,
    };

    try {
      addLog(t('initiatingTest'));

      const res = await fetch('/api/tests/boundary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider: providerData,
          min_chars: params.min_chars,
          max_chars: params.max_chars,
          tolerance: params.tolerance,
        }),
      });

      const data = await res.json();

      if (res.ok) {
        setResult(data);
        addLog(`${t('boundaryFound')}: ${data.max_chars?.toLocaleString()} chars (~${data.max_tokens_estimate?.toLocaleString()} tokens)`);
      } else {
        throw new Error(data.detail || 'Request failed');
      }
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMsg);
      addLog(`ERROR: ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const testOptions = [
    { id: 'boundary' as TestType, icon: Target, label: t('boundaryTest'), desc: t('binarySearch') },
    { id: 'needle' as TestType, icon: Search, label: t('haystackTest'), desc: t('positionRetrieval') },
    { id: 'tps' as TestType, icon: Gauge, label: t('tpsPerformance'), desc: t('throughputTest') },
    { id: 'stability' as TestType, icon: Shield, label: t('stabilityTest'), desc: t('consistencyCheck') },
  ];

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">{t('runTest')}</h1>
        <p className="text-gray-500 mt-1">{t('providerConfig')}</p>
      </div>

      {/* Provider Config */}
      <div className="card mb-6">
        <div className="card-header border-b border-gray-100 px-6 py-4">
          <h2 className="text-base font-semibold text-gray-900 flex items-center gap-2">
            <Settings size={18} className="text-blue-600" />
            {t('providerConfig')}
          </h2>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="label">{t('name')}</label>
              <input
                type="text"
                className="input"
                placeholder={t('namePlaceholder')}
                value={provider.name}
                onChange={(e) => setProvider({ ...provider, name: e.target.value })}
              />
            </div>
            <div>
              <label className="label">{t('type')}</label>
              <select
                className="input"
                value={provider.type}
                onChange={(e) => setProvider({ ...provider, type: e.target.value })}
              >
                <option value="openai">{t('openaiCompatible')}</option>
                <option value="anthropic">{t('anthropicClaude')}</option>
                <option value="ollama">{t('ollamaLocal')}</option>
                <option value="vllm">{t('vllmServer')}</option>
              </select>
            </div>
            <div>
              <label className="label">{t('apiEndpoint')}</label>
              <input
                type="text"
                className="input"
                placeholder={t('endpointPlaceholder')}
                value={provider.base_url}
                onChange={(e) => setProvider({ ...provider, base_url: e.target.value })}
              />
            </div>
            <div>
              <label className="label">{t('model')}</label>
              <input
                type="text"
                className="input"
                placeholder={t('modelPlaceholder')}
                value={provider.model}
                onChange={(e) => setProvider({ ...provider, model: e.target.value })}
              />
            </div>
            <div className="sm:col-span-2">
              <label className="label">{t('apiKey')}</label>
              <input
                type="password"
                className="input"
                placeholder={t('keyPlaceholder')}
                value={provider.api_key || ''}
                onChange={(e) => setProvider({ ...provider, api_key: e.target.value })}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Test Selection */}
      <div className="card mb-6">
        <div className="card-header border-b border-gray-100 px-6 py-4">
          <h2 className="text-base font-semibold text-gray-900 flex items-center gap-2">
            <Target size={18} className="text-purple-600" />
            {t('testSelection')}
          </h2>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-6">
            {testOptions.map((test) => (
              <label
                key={test.id}
                className={`flex items-start gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
                  tests.includes(test.id)
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <input
                  type="checkbox"
                  className="checkbox mt-0.5"
                  checked={tests.includes(test.id)}
                  onChange={() => {
                    setTests(prev =>
                      prev.includes(test.id)
                        ? prev.filter((t) => t !== test.id)
                        : [...prev, test.id]
                    );
                  }}
                />
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <test.icon size={16} className={tests.includes(test.id) ? 'text-blue-600' : 'text-gray-400'} />
                    <span className={`font-medium ${tests.includes(test.id) ? 'text-gray-900' : 'text-gray-600'}`}>
                      {test.label}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500">{test.desc}</p>
                </div>
              </label>
            ))}
          </div>

          {tests.includes('boundary') && (
            <div className="p-4 bg-gray-50 rounded-lg">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('boundaryParams')}</h3>
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="label">{t('minChars')}</label>
                  <input
                    type="number"
                    className="input"
                    value={params.min_chars}
                    onChange={(e) => setParams({ ...params, min_chars: parseInt(e.target.value) || 0 })}
                  />
                </div>
                <div>
                  <label className="label">{t('maxChars')}</label>
                  <input
                    type="number"
                    className="input"
                    value={params.max_chars}
                    onChange={(e) => setParams({ ...params, max_chars: parseInt(e.target.value) || 0 })}
                  />
                </div>
                <div>
                  <label className="label">{t('tolerance')}</label>
                  <input
                    type="number"
                    className="input"
                    value={params.tolerance}
                    onChange={(e) => setParams({ ...params, tolerance: parseInt(e.target.value) || 0 })}
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Run Button */}
      <button
        onClick={handleTest}
        disabled={loading || !provider.base_url || !provider.model || tests.length === 0}
        className="btn btn-primary w-full py-3 text-base font-semibold"
      >
        {loading ? (
          <>
            <div className="spinner" />
            {t('runningTests')}
          </>
        ) : (
          <>
            <Play size={18} />
            {t('executeTests')}
          </>
        )}
      </button>

      {/* Error */}
      {error && (
        <div className="card mt-6 border-red-200 bg-red-50">
          <div className="card-body flex items-start gap-3">
            <AlertCircle className="text-red-500 shrink-0 mt-0.5" size={20} />
            <div>
              <h4 className="font-medium text-red-800">{t('testFailed')}</h4>
              <p className="text-sm text-red-600 mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="card mt-6 fade-in">
          <div className="card-header border-b border-gray-100 px-6 py-4 flex items-center justify-between">
            <h2 className="text-base font-semibold text-gray-900 flex items-center gap-2">
              <CheckCircle size={18} className="text-green-600" />
              {t('testResults')}
            </h2>
            <button
              onClick={() => navigator.clipboard.writeText(JSON.stringify(result, null, 2))}
              className="btn btn-ghost text-sm"
            >
              <Copy size={14} />
              {t('copyJson')}
            </button>
          </div>
          <div className="card-body">
            {'max_chars' in result && (
              <div className="grid grid-cols-3 gap-6 mb-6">
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <div className="stat-value text-blue-600">{(result as BoundaryResult).max_chars?.toLocaleString()}</div>
                  <div className="stat-label">{t('maxCharacters')}</div>
                </div>
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <div className="stat-value text-green-600">{(result as BoundaryResult).max_tokens_estimate?.toLocaleString()}</div>
                  <div className="stat-label">{t('estTokens')}</div>
                </div>
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <div className="stat-value text-purple-600">{(result as BoundaryResult).iterations}</div>
                  <div className="stat-label">{t('iterations')}</div>
                </div>
              </div>
            )}

            <div className="code-block">
              <div className="code-header">
                <div className="code-dot code-dot-red" />
                <div className="code-dot code-dot-yellow" />
                <div className="code-dot code-dot-green" />
                <span className="ml-3 text-gray-400 text-sm">{t('testOutput')}</span>
              </div>
              <div className="p-4 max-h-64 overflow-auto">
                {logs.map((log, i) => (
                  <div key={i} className="text-green-400">$ {log}</div>
                ))}
                <div className="text-gray-400 mt-2">Result: {JSON.stringify(result, null, 2)}</div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================
// REPORTS PAGE
// ============================================

function ReportsPage() {
  const { t } = useI18n();
  const [reports, setReports] = useState<TestReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedReport, setSelectedReport] = useState<TestReport | null>(null);

  useEffect(() => {
    fetch('/api/reports?limit=50')
      .then((res) => res.json())
      .then((data) => {
        setReports(data);
        setLoading(false);
      });
  }, []);

  const getTestTypeIcon = (type: string) => {
    switch (type) {
      case 'boundary': return Target;
      case 'needle': return Search;
      case 'tps': return Gauge;
      case 'stability': return Shield;
      default: return Activity;
    }
  };

  const getTestTypeColor = (type: string) => {
    switch (type) {
      case 'boundary': return 'text-blue-600 bg-blue-100';
      case 'needle': return 'text-purple-600 bg-purple-100';
      case 'tps': return 'text-green-600 bg-green-100';
      case 'stability': return 'text-orange-600 bg-orange-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{t('testHistory')}</h1>
          <p className="text-gray-500 mt-1">{t('viewAndAnalyze')}</p>
        </div>
        <button
          onClick={() => {
            setLoading(true);
            fetch('/api/reports?limit=50')
              .then((res) => res.json())
              .then((data) => {
                setReports(data);
                setLoading(false);
              });
          }}
          className="btn btn-secondary"
        >
          <RefreshCw size={16} />
          {t('refresh')}
        </button>
      </div>

      {loading ? (
        <div className="card p-12 text-center">
          <div className="spinner mx-auto mb-4" style={{ width: 32, height: 32 }} />
          <p className="text-gray-500">{t('loading')}</p>
        </div>
      ) : reports.length === 0 ? (
        <div className="card p-12 text-center">
          <FileText className="mx-auto text-gray-300 mb-4" size={48} />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">{t('noTestHistory')}</h3>
          <p className="text-gray-500">{t('runFirstTest')}</p>
        </div>
      ) : (
        <div className="card overflow-hidden">
          <table className="table">
            <thead>
              <tr>
                <th>{t('type')}</th>
                <th>{t('name')}</th>
                <th>{t('success')}</th>
                <th>{t('date')}</th>
                <th>{t('actions')}</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((report) => {
                const Icon = getTestTypeIcon(report.test_type);
                return (
                  <tr key={report.id}>
                    <td>
                      <div className="flex items-center gap-3">
                        <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${getTestTypeColor(report.test_type)}`}>
                          <Icon size={16} />
                        </div>
                        <span className="font-medium capitalize">{report.test_type}</span>
                      </div>
                    </td>
                    <td className="font-mono text-sm text-gray-600">{report.provider_name}</td>
                    <td>
                      <span className={`badge ${report.success ? 'badge-success' : 'badge-error'}`}>
                        {report.success ? t('success') : t('failed')}
                      </span>
                    </td>
                    <td className="text-gray-500 text-sm">
                      {new Date(report.created_at).toLocaleString()}
                    </td>
                    <td>
                      <button
                        onClick={() => setSelectedReport(report)}
                        className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                      >
                        <ExternalLink size={16} />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal */}
      {selectedReport && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" onClick={() => setSelectedReport(null)}>
          <div className="card max-w-2xl w-full max-h-[80vh] overflow-auto" onClick={(e) => e.stopPropagation()}>
            <div className="card-header border-b border-gray-100 px-6 py-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">{t('report')} #{selectedReport.id}</h2>
              <button
                onClick={() => setSelectedReport(null)}
                className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg"
              >
                <X size={18} />
              </button>
            </div>
            <div className="p-6">
              <div className="code-block">
                <div className="code-header">
                  <div className="code-dot code-dot-red" />
                  <div className="code-dot code-dot-yellow" />
                  <div className="code-dot code-dot-green" />
                </div>
                <div className="p-4 max-h-96 overflow-auto">
                  <pre className="text-sm">{JSON.stringify(selectedReport, null, 2)}</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================
// PROVIDERS PAGE
// ============================================

function ProvidersPage() {
  const { t } = useI18n();

  const providers = [
    { name: 'OpenAI', icon: '🤖', type: 'openai' },
    { name: 'Anthropic', icon: '🧠', type: 'anthropic' },
    { name: 'Ollama', icon: '🦙', type: 'ollama' },
    { name: 'vLLM', icon: '⚡', type: 'vllm' },
  ];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">{t('providerConfiguration')}</h1>
        <p className="text-gray-500 mt-1">{t('manageSettings')}</p>
      </div>

      <div className="card mb-6">
        <div className="card-header border-b border-gray-100 px-6 py-4">
          <h2 className="text-base font-semibold text-gray-900 flex items-center gap-2">
            <Database size={18} className="text-blue-600" />
            {t('configurationFile')}
          </h2>
        </div>
        <div className="card-body">
          <p className="text-gray-600 mb-4">{t('providersConfigured')}</p>

          <div className="code-block">
            <div className="code-header">
              <div className="code-dot code-dot-red" />
              <div className="code-dot code-dot-yellow" />
              <div className="code-dot code-dot-green" />
              <span className="ml-3 text-gray-400 text-sm">config.yaml</span>
            </div>
            <div className="p-4">
              <div className="text-gray-500"># {t('exampleConfiguration')}</div>
              <div className="mt-2 text-blue-400">providers:</div>
              <div className="ml-4 text-green-400">- name: <span className="text-amber-300">"OpenAI GPT-4"</span></div>
              <div className="ml-6 text-cyan-300">type: openai</div>
              <div className="ml-6 text-cyan-300">base_url: <span className="text-amber-300">"https://api.openai.com/v1"</span></div>
              <div className="ml-6 text-cyan-300">model: <span className="text-amber-300">"gpt-4-turbo"</span></div>
              <div className="ml-6 text-cyan-300">api_key: <span className="text-purple-300">{"${OPENAI_API_KEY}"}</span></div>
            </div>
          </div>

          <p className="mt-4 text-gray-500 text-sm">
            {t('useCommand')} <code className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm font-mono">ctx-probe test --config config.yaml</code>
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {providers.map((provider) => (
          <div key={provider.type} className="card p-5">
            <div className="flex items-center gap-4">
              <div className="text-3xl">{provider.icon}</div>
              <div className="flex-1">
                <h3 className="font-medium text-gray-900">{provider.name}</h3>
                <p className="text-xs text-gray-500">{t('ready')}</p>
              </div>
              <span className="badge badge-success">{t('ready')}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ============================================
// MAIN APP
// ============================================

export default function App() {
  const [currentPage, setCurrentPage] = useState<Page>('home');
  const [lang, setLang] = useState<Language>(() => {
    const saved = localStorage.getItem('lang');
    return (saved === 'en' || saved === 'zh') ? saved : 'en';
  });

  const t = useCallback((key: TranslationKey) => translations[lang][key], [lang]);

  const toggleLang = useCallback(() => {
    setLang(prev => {
      const next = prev === 'en' ? 'zh' : 'en';
      localStorage.setItem('lang', next);
      return next;
    });
  }, []);

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <HomePage onNavigate={setCurrentPage} />;
      case 'test':
        return <TestPage />;
      case 'reports':
        return <ReportsPage />;
      case 'providers':
        return <ProvidersPage />;
      default:
        return <HomePage onNavigate={setCurrentPage} />;
    }
  };

  return (
    <I18nContext.Provider value={{ lang, t, toggleLang }}>
      <div className="min-h-screen bg-gray-50">
        <TopNav currentPage={currentPage} onNavigate={setCurrentPage} />
        <main>{renderPage()}</main>
      </div>
    </I18nContext.Provider>
  );
}
