<template>
  <footer class="bg-italia-dark text-slate-200 mt-auto border-t-4 border-brand-accent no-print">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div>
          <div class="text-sm font-bold uppercase tracking-wider text-brand-accent mb-2">
            {{ branding.org_name }}
          </div>
          <p class="text-xs text-slate-300 leading-relaxed">
            <template v-if="branding.org_subtitle">{{ branding.org_subtitle }}<br></template>
            <template v-if="branding.org_office">{{ branding.org_office }}<br></template>
            <template v-if="branding.org_address">{{ branding.org_address }}</template>
          </p>
        </div>

        <div>
          <div class="text-sm font-bold uppercase tracking-wider text-brand-accent mb-2">
            Valutazione Partecipativa
          </div>
          <p class="text-xs text-slate-300 leading-relaxed">
            Strumento di governo aperto per il miglioramento continuo delle prestazioni pubbliche
            attraverso il coinvolgimento attivo dei cittadini, delle imprese e del terzo settore.
          </p>
        </div>

        <div>
          <div class="text-sm font-bold uppercase tracking-wider text-brand-accent mb-2">
            Canali Istituzionali &amp; Supporto
          </div>
          <ul class="text-xs space-y-1.5 text-slate-300">
            <li v-if="branding.org_email">
              Email: <a :href="`mailto:${branding.org_email}`" class="underline hover:text-white">{{ branding.org_email }}</a>
            </li>
            <li v-if="branding.org_pec">
              PEC: <a :href="`mailto:${branding.org_pec}`" class="underline hover:text-white">{{ branding.org_pec }}</a>
            </li>
            <li>Assistenza: <router-link to="/segnalazioni" class="underline hover:text-white">Segnalazioni &amp; Helpdesk</router-link></li>
            <li>Bug Software: <router-link to="/segnala-bug" class="underline hover:text-white">🐛 Segnala un Bug della Piattaforma</router-link></li>
            <li v-if="branding.org_portal_url">
              Portale Ufficiale:
              <a :href="branding.org_portal_url" target="_blank" rel="noopener" class="underline hover:text-white">
                {{ portalHost }}
              </a>
            </li>
          </ul>
        </div>
      </div>

      <div class="mt-8 pt-6 border-t border-slate-700/60 flex flex-col sm:flex-row items-center justify-between text-[11px] text-slate-400">
        <div>
          © {{ new Date().getFullYear() }} {{ branding.org_name }} - Piattaforma di Monitoraggio Valutazione Partecipativa
        </div>
        <div class="flex space-x-4 mt-2 sm:mt-0">
          <span>Standard AgID / Designers Italia</span>
          <span>•</span>
          <span>Accessibilità e Trasparenza</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { computed } from 'vue'
import { useBranding } from '../stores/branding'

const { branding } = useBranding()

const portalHost = computed(() => {
  if (!branding.org_portal_url) return ''
  try {
    return new URL(branding.org_portal_url).hostname.replace(/^www\./, '')
  } catch {
    return branding.org_portal_url
  }
})
</script>
