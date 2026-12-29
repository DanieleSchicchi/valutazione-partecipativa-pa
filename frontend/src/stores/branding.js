import { reactive } from 'vue'

const brandingState = reactive({
  loaded: false,
  project_name: 'Valutazione Partecipativa',
  org_name: 'Ente Pubblico',
  org_subtitle: 'Struttura di Coordinamento',
  org_acronym: 'PA',
  org_office: 'Ufficio Valutazione Partecipativa e Performance',
  org_address: '',
  org_email: 'valutazionepartecipativa@ente.example.it',
  org_pec: '',
  org_portal_url: '',
  platform_url: typeof window !== 'undefined' && window.location?.origin
    ? window.location.origin
    : 'http://localhost:8005',
  org_regulatory_ref: 'Ai sensi del D.Lgs. n. 150/2009 e s.m.i. e del PIAO vigente',
  primary_color: '#0066cc',
  primary_dark_color: '#004080',
  accent_color: '#f59e0b',
  accent_secondary_color: '#004080'
})

function hexToRgbChannels(hex, fallback) {
  if (typeof hex !== 'string') return fallback
  const clean = hex.trim().replace(/^#/, '')
  let full = clean
  if (clean.length === 3) {
    full = clean.split('').map(c => c + c).join('')
  }
  if (!/^[0-9a-fA-F]{6}$/.test(full)) return fallback
  const num = parseInt(full, 16)
  return `${(num >> 16) & 255} ${(num >> 8) & 255} ${num & 255}`
}

function applyTheme(cfg) {
  if (typeof document === 'undefined') return
  const root = document.documentElement
  root.style.setProperty('--brand-primary', hexToRgbChannels(cfg.primary_color, '0 102 204'))
  root.style.setProperty('--brand-primary-dark', hexToRgbChannels(cfg.primary_dark_color, '0 64 128'))
  root.style.setProperty('--brand-accent', hexToRgbChannels(cfg.accent_color, '245 158 11'))
  root.style.setProperty('--brand-accent-secondary', hexToRgbChannels(cfg.accent_secondary_color, '0 64 128'))

  if (cfg.org_name) {
    document.title = `Valutazione Partecipativa | ${cfg.org_name}`
  }
}

let loadPromise = null

export function loadBranding() {
  if (loadPromise) return loadPromise
  applyTheme(brandingState)

  loadPromise = fetch('/api/config/public')
    .then(res => (res.ok ? res.json() : null))
    .then(data => {
      if (data && typeof data === 'object') {
        Object.assign(brandingState, data)
        applyTheme(brandingState)
      }
      brandingState.loaded = true
      return brandingState
    })
    .catch(() => {
      brandingState.loaded = true
      return brandingState
    })

  return loadPromise
}

export function useBranding() {
  return {
    branding: brandingState,
    loadBranding
  }
}
