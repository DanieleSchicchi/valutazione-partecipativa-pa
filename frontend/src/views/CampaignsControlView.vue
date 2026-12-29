<template>
  <div class="space-y-6 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
    <!-- Header & Breadcrumbs -->
    <div class="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center space-x-2 text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">
            <span>{{ branding.org_name }}</span>
            <template v-if="branding.org_subtitle">
              <span>•</span>
              <span>{{ branding.org_subtitle }}</span>
            </template>
            <span>•</span>
            <span class="text-italia-blue">Struttura di Coordinamento</span>
          </div>
          <h2 class="text-2xl font-black text-italia-dark tracking-tight flex items-center gap-2.5">
            <span>Dashboard di Controllo Cicli & Annualità</span>
            <span class="text-xs px-2.5 py-0.5 rounded-full font-bold bg-slate-100 text-slate-700 border border-slate-300">
              Pannello Operativo
            </span>
          </h2>
          <p class="text-sm text-slate-600 mt-1">
            Controllo istituzionale per l'apertura, chiusura e sospensione temporanea della Valutazione Partecipativa e gestione del calendario solare annuale.
          </p>
        </div>

        <div class="flex items-center gap-3">
          <router-link
            to="/dashboard"
            class="px-3.5 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold transition-all flex items-center space-x-1.5 shadow-xs"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
            </svg>
            <span>Torna al Cruscotto Generale</span>
          </router-link>

          <router-link
            to="/strutture"
            class="px-3.5 py-2 rounded-lg bg-italia-light text-italia-dark hover:bg-italia-blue hover:text-white border border-italia-blue/20 text-xs font-bold transition-all flex items-center space-x-1.5 shadow-2xs"
            title="Gestione perimetro strutture e importazione CSV"
          >
            <span>🏛️ Gestione Strutture</span>
          </router-link>

          <button
            @click="openNewCampaignModal"
            class="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            <span>+ Avvia Nuova Annualità</span>
          </button>
        </div>
      </div>

      <!-- Institutional Rules Banner + Sospendi / Chiudi / Elimina Guide -->
      <div class="mt-6 space-y-4">
        <div class="p-4 rounded-xl border border-sky-200 bg-gradient-to-r from-sky-50 to-indigo-50/50 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div class="flex items-start space-x-3.5">
            <div class="w-10 h-10 rounded-lg bg-italia-blue text-white flex items-center justify-center font-bold text-lg shrink-0 shadow-xs">
              ⚖️
            </div>
            <div class="text-xs text-slate-700 space-y-1">
              <div class="font-bold text-italia-dark uppercase tracking-wide">
                Regole Istituzionali di Vigenza del Ciclo di Valutazione
              </div>
              <div class="text-slate-600 leading-relaxed space-y-0.5">
                <div><strong>1. Unicità dell'anno in corso:</strong> Solo <u>un anno</u> può essere attivo contemporaneamente. L'attivazione di un ciclo annuale chiude automaticamente qualsiasi altro ciclo precedente.</div>
                <div><strong>2. Chiusura automatica a scadenza:</strong> Le date predefinite coprono l'anno solare (<strong>1° Gennaio – 31 Dicembre</strong>), ma sono <u>personalizzabili</u> dal Coordinamento (es. per avvii posticipati o proroghe). Superata la data di fine, la procedura si chiude automaticamente e transita nell'archivio storico a sola consultazione.</div>
              </div>
            </div>
          </div>

          <div class="shrink-0 bg-white/80 border border-slate-200 rounded-lg px-4 py-2.5 text-center shadow-xs">
            <div class="text-[10px] uppercase font-bold text-slate-400">Data Corrente Sistema</div>
            <div class="text-sm font-black text-slate-800">{{ todayFormatted }}</div>
            <div class="text-[10px] text-slate-500 font-medium">Anno Solare: {{ currentYear }}</div>
          </div>
        </div>

        <!-- Clear 3-column guide: Sospendi vs Chiudi vs Elimina -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div class="p-3.5 rounded-xl border border-amber-200 bg-amber-50/60 space-y-1">
            <div class="text-xs font-black text-amber-900 flex items-center gap-1.5">
              <span>⏸️</span>
              <span>Sospendi Annualità</span>
              <span class="ml-auto text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-300">Temporanea</span>
            </div>
            <p class="text-[11px] text-amber-900/90 leading-relaxed">
              <strong>Congela momentaneamente</strong> la compilazione da parte dei referenti (es. per verifiche o proroghe). Le schede restano in <strong>sola lettura</strong> senza perdere dati. È <strong>sempre reversibile</strong> cliccando su <em>"Revoca Sospensione"</em>.
            </p>
          </div>

          <div class="p-3.5 rounded-xl border border-slate-200 bg-slate-50/80 space-y-1">
            <div class="text-xs font-black text-slate-800 flex items-center gap-1.5">
              <span>🔒</span>
              <span>Chiudi Annualità</span>
              <span class="ml-auto text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-200 text-slate-700">Archiviazione</span>
            </div>
            <p class="text-[11px] text-slate-600 leading-relaxed">
              <strong>Conclude anticipatamente</strong> il ciclo (prima della data di fine) e sposta l'annualità nell'<strong>Archivio Storico</strong> in sola consultazione. I dati e i PDF restano sempre accessibili; può essere riaperta manualmente se il termine non è scaduto (o previa proroga della data di fine).
            </p>
          </div>

          <div class="p-3.5 rounded-xl border border-rose-200 bg-rose-50/60 space-y-1">
            <div class="text-xs font-black text-rose-900 flex items-center gap-1.5">
              <span>🗑️</span>
              <span>Elimina Annualità</span>
              <span class="ml-auto text-[10px] font-bold px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 border border-rose-300">Solo se Vuota</span>
            </div>
            <p class="text-[11px] text-rose-900/90 leading-relaxed">
              <strong>Rimuove definitivamente</strong> dal database un'annualità creata per errore, <strong>solo se completamente vuota</strong> (nessuna prestazione scelta, fase avviata, allegato o nota). Le annualità con dati sono protette e il tasto non viene abilitato.
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Feedback messages -->
    <div v-if="successMsg" class="p-4 bg-emerald-50 border border-emerald-300 rounded-xl flex items-center justify-between text-emerald-800 text-xs shadow-xs">
      <div class="flex items-center space-x-2">
        <span>✅</span>
        <span class="font-semibold">{{ successMsg }}</span>
      </div>
      <button @click="successMsg = ''" class="text-emerald-600 hover:text-emerald-900 font-bold">✕</button>
    </div>

    <div v-if="errorMsg" class="p-4 bg-red-50 border border-red-300 rounded-xl flex items-center justify-between text-red-800 text-xs shadow-xs">
      <div class="flex items-center space-x-2">
        <span>⚠️</span>
        <span class="font-semibold">{{ errorMsg }}</span>
      </div>
      <button @click="errorMsg = ''" class="text-red-600 hover:text-red-900 font-bold">✕</button>
    </div>

    <!-- Active / Suspended Campaign Highlight Card -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div 
        class="md:col-span-2 rounded-2xl p-5 border shadow-sm transition-all"
        :class="activeCampaign 
          ? (activeCampaign.is_suspended ? 'bg-gradient-to-br from-amber-50 to-white border-amber-300' : 'bg-gradient-to-br from-emerald-50 to-white border-emerald-200')
          : 'bg-gradient-to-br from-slate-50 to-white border-slate-200'"
      >
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="relative flex h-3 w-3" v-if="activeCampaign && !activeCampaign.is_suspended">
              <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span class="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </span>
            <span v-else-if="activeCampaign && activeCampaign.is_suspended" class="h-3 w-3 rounded-full bg-amber-500 animate-pulse"></span>
            <span v-else class="h-3 w-3 rounded-full bg-slate-400"></span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500">Stato Valutazione Partecipativa</span>
          </div>

          <span 
            v-if="activeCampaign && activeCampaign.is_suspended" 
            class="text-[11px] font-extrabold uppercase px-3 py-1 rounded-full bg-amber-100 text-amber-900 border border-amber-300 shadow-2xs"
          >
            Annualità {{ activeCampaign.year }} in SOSPENSIONE
          </span>
          <span 
            v-else-if="activeCampaign" 
            class="text-[11px] font-extrabold uppercase px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300"
          >
            Annualità {{ activeCampaign.year }} Aperta & In Corso
          </span>
          <span 
            v-else 
            class="text-[11px] font-extrabold uppercase px-3 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-300"
          >
            Nessuna Annualità Attiva
          </span>
        </div>

        <div v-if="activeCampaign" class="mt-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h3 class="text-2xl font-black text-slate-900 flex items-center gap-2">
              <span>Ciclo Annuale {{ activeCampaign.year }}</span>
              <span v-if="activeCampaign.is_suspended" class="text-xs font-bold text-amber-700 bg-amber-100 px-2 py-0.5 rounded">
                Congelata Temporaneamente
              </span>
            </h3>

            <p class="text-xs text-slate-600 mt-1" v-if="!activeCampaign.is_suspended">
              Periodo di vigenza: <strong>{{ formatDate(activeCampaign.start_date) }}</strong> – <strong>{{ formatDate(activeCampaign.end_date) }}</strong>.
              Le {{ activeCampaign.evaluations_count ?? 0 }} strutture partecipanti possono inserire ed aggiornare le 5 fasi procedimentali.
            </p>
            <p class="text-xs text-amber-800 mt-1 font-medium" v-else>
              ⏸️ L'annualità è posta in <strong>sospensione temporanea</strong>. Le schede delle strutture sono congelate in sola lettura. I referenti non possono apportare modifiche fino alla revoca della sospensione.
            </p>

            <div class="mt-3 flex items-center gap-4 text-xs flex-wrap">
              <span class="text-slate-500">
                Avanzamento medio: <strong class="text-slate-800">{{ activeCampaign.average_progress || 0 }}%</strong>
              </span>
              <span class="text-slate-300">•</span>
              <span class="text-slate-500">
                Termine chiusura automatica: <strong class="text-emerald-700">{{ formatDate(activeCampaign.end_date) }} (ore 23:59)</strong>
              </span>
            </div>
          </div>

          <div class="flex sm:flex-col items-center gap-2 shrink-0">
            <!-- If suspended: Resume button -->
            <button
              v-if="activeCampaign.is_suspended"
              @click="confirmResume(activeCampaign)"
              class="w-full px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition-all flex items-center justify-center space-x-1.5 shadow-md"
            >
              <span>▶️</span>
              <span>Revoca Sospensione</span>
            </button>

            <!-- If active & not suspended: Suspend button -->
            <button
              v-else
              @click="confirmSuspend(activeCampaign)"
              class="w-full px-4 py-2 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-300 text-xs font-bold transition-all flex items-center justify-center space-x-1.5 shadow-2xs"
            >
              <span>⏸️</span>
              <span>Metti in Sospensione</span>
            </button>

            <!-- Edit dates button -->
            <button
              @click="openEditDatesModal(activeCampaign)"
              class="w-full px-4 py-2 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-800 border border-indigo-200 text-xs font-bold transition-all flex items-center justify-center space-x-1.5 shadow-2xs cursor-pointer"
            >
              <span>📅</span>
              <span>Modifica Date</span>
            </button>

            <!-- Close button -->
            <button
              @click="confirmDeactivate(activeCampaign)"
              class="w-full px-4 py-2 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 border border-red-200 text-xs font-bold transition-all flex items-center justify-center space-x-1.5 shadow-2xs"
            >
              <span>🔒</span>
              <span>Chiudi Annualità</span>
            </button>

            <!-- Delete button if empty -->
            <button
              v-if="activeCampaign.is_empty"
              @click="confirmDelete(activeCampaign)"
              class="w-full px-4 py-2 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-300 text-xs font-bold transition-all flex items-center justify-center space-x-1.5 shadow-2xs cursor-pointer"
            >
              <span>🗑️</span>
              <span>Elimina (Annualità Vuota)</span>
            </button>

            <router-link
              :to="{ path: '/dashboard', query: { campaign_id: activeCampaign.id } }"
              class="w-full px-4 py-2 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold transition-all text-center shadow-xs"
            >
              Vai al Monitoraggio →
            </router-link>
          </div>
        </div>

        <div v-else class="mt-4">
          <h3 class="text-lg font-black text-slate-800">Nessuna Valutazione Partecipativa Aperta</h3>
          <p class="text-xs text-slate-600 mt-1">
            Tutte le annualità censite sono attualmente chiuse o archiviate. È possibile riaprire manualmente un'annualità non scaduta tra quelle elencate sotto oppure avviare una nuova annualità.
          </p>
        </div>
      </div>

      <!-- Quick Summary Stats Card -->
      <div class="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm flex flex-col justify-between">
        <div class="text-xs font-bold text-slate-500 uppercase tracking-wider">Riepilogo Campagne Censite</div>
        <div class="grid grid-cols-2 gap-3 my-3">
          <div class="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <div class="text-[10px] uppercase font-bold text-slate-400">Annualità Totali</div>
            <div class="text-2xl font-black text-slate-800">{{ campaigns.length }}</div>
          </div>
          <div class="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <div class="text-[10px] uppercase font-bold text-slate-400">Archivi Storici</div>
            <div class="text-2xl font-black text-slate-500">
              {{ campaigns.filter(c => !c.is_active).length }}
            </div>
          </div>
        </div>
        <div class="text-[11px] text-slate-500">
          Integrità amministrativa garantita: le annualità contenenti dati sono protette da cancellazione.
        </div>
      </div>
    </div>

    <!-- Campaigns Control Matrix Table -->
    <div class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="p-5 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-slate-50/50">
        <div>
          <h3 class="text-base font-bold text-slate-900 flex items-center gap-2">
            <span>Registro di Controllo delle Annualità</span>
            <span class="text-xs px-2 py-0.5 rounded-full bg-slate-200 text-slate-700 font-semibold">
              {{ campaigns.length }} Cicli
            </span>
          </h3>
          <p class="text-xs text-slate-500 mt-0.5">
            Gestione dei cicli di valutazione. Personalizzazione date di vigenza, apertura, sospensione e chiusura per ciascuna annualità.
          </p>
        </div>

        <button
          @click="fetchData"
          :disabled="loading"
          class="px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold transition-all flex items-center space-x-1.5 self-start sm:self-auto shadow-2xs"
        >
          <svg class="w-3.5 h-3.5" :class="{ 'animate-spin': loading }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
          </svg>
          <span>Aggiorna Dati</span>
        </button>
      </div>

      <!-- Table -->
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="border-b border-slate-200 bg-slate-100/75 text-[11px] font-bold text-slate-600 uppercase tracking-wider">
              <th class="py-3 px-4">Annualità</th>
              <th class="py-3 px-4">Periodo di Vigenza</th>
              <th class="py-3 px-4">Stato Istituzionale</th>
              <th class="py-3 px-4">Strutture Inizializzate</th>
              <th class="py-3 px-4">Avanzamento</th>
              <th class="py-3 px-4 text-right">Comandi di Controllo</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-xs">
            <tr 
              v-for="camp in campaigns" 
              :key="camp.id"
              class="hover:bg-slate-50/80 transition-colors"
              :class="camp.is_suspended ? 'bg-amber-50/30' : (camp.is_active ? 'bg-emerald-50/20' : '')"
            >
              <!-- Year -->
              <td class="py-3.5 px-4 font-black text-slate-900 flex items-center space-x-2">
                <span class="text-base">{{ camp.year }}</span>
                <span 
                  v-if="camp.year === currentYear" 
                  class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-100 text-blue-800"
                >
                  Anno Solare Corrente
                </span>
              </td>

              <!-- Validity dates -->
              <td class="py-3.5 px-4 text-slate-600">
                <div class="font-semibold text-slate-800">
                  {{ formatDate(camp.start_date) }} – {{ formatDate(camp.end_date) }}
                </div>
                <div class="text-[10px] text-slate-400">
                  {{ isStandardSolarPeriod(camp) ? 'Anno solare standard (01/01 – 31/12)' : 'Periodo personalizzato' }}
                </div>
              </td>

              <!-- Status -->
              <td class="py-3.5 px-4">
                <div v-if="camp.is_suspended" class="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-black bg-amber-100 text-amber-900 border border-amber-300 shadow-2xs">
                  <span>⏸️</span>
                  <span>SOSPESA (IN SOSPENSIONE)</span>
                </div>
                <div v-else-if="camp.is_active" class="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-black bg-emerald-100 text-emerald-800 border border-emerald-300 shadow-2xs">
                  <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  <span>IN CORSO (APERTA)</span>
                </div>
                <div v-else-if="camp.is_expired" class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-600 border border-slate-300">
                  <span>⌛ SCADUTA ({{ formatDate(camp.end_date) }})</span>
                </div>
                <div v-else-if="isFuture(camp)" class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-bold bg-sky-100 text-sky-800 border border-sky-300">
                  <span>📅 PROGRAMMATA</span>
                </div>
                <div v-else class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-600 border border-slate-200">
                  <span>🔒 CHIUSA / ARCHIVIO</span>
                </div>
              </td>

              <!-- Departments count -->
              <td class="py-3.5 px-4 text-slate-700">
                <span class="font-bold text-slate-800">{{ camp.evaluations_count ?? 0 }}</span>
                <span class="text-slate-500"> / {{ camp.total_departments || camp.evaluations_count || 0 }} Strutture</span>
              </td>

              <!-- Progress bar -->
              <td class="py-3.5 px-4 min-w-[140px]">
                <div class="flex items-center justify-between text-[11px] font-bold text-slate-700 mb-1">
                  <span>{{ camp.average_progress || 0 }}%</span>
                  <span class="text-[10px] text-slate-400">{{ camp.completed_evaluations_count || 0 }} chiuse</span>
                </div>
                <div class="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                  <div 
                    class="h-full rounded-full transition-all"
                    :class="camp.is_suspended ? 'bg-amber-500' : (camp.is_active ? 'bg-emerald-500' : 'bg-slate-400')"
                    :style="{ width: `${camp.average_progress || 0}%` }"
                  ></div>
                </div>
              </td>

              <!-- Action Controls -->
              <td class="py-3.5 px-4 text-right">
                <div class="flex items-center justify-end space-x-2">
                  <!-- Edit Dates button (always available to Coordinator) -->
                  <button
                    @click="openEditDatesModal(camp)"
                    title="Personalizza data di inizio e fine (o proroga scadenza) dell'annualità"
                    class="px-2.5 py-1 rounded-md bg-indigo-50 hover:bg-indigo-100 text-indigo-800 border border-indigo-200 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs cursor-pointer"
                  >
                    <span>📅</span>
                    <span>Date</span>
                  </button>

                  <!-- Case 1: Suspended campaign -> Resume button -->
                  <button
                    v-if="camp.is_suspended"
                    @click="confirmResume(camp)"
                    title="Revoca la sospensione e ripristina la piena operatività"
                    class="px-2.5 py-1 rounded-md bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs"
                  >
                    <span>▶️</span>
                    <span>Revoca Sospensione</span>
                  </button>

                  <!-- Case 2: Active campaign -> Suspend button -->
                  <button
                    v-if="camp.is_active && !camp.is_suspended"
                    @click="confirmSuspend(camp)"
                    title="Pone temporaneamente l'annualità in stato di sospensione"
                    class="px-2.5 py-1 rounded-md bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-300 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs"
                  >
                    <span>⏸️</span>
                    <span>Sospendi</span>
                  </button>

                  <!-- Case 3: Inactive campaign -> Open / Activate button (if not expired) -->
                  <button
                    v-if="!camp.is_active && !camp.is_expired"
                    @click="confirmActivate(camp)"
                    title="Apri manualmente questa annualità (chiude qualsiasi altra)"
                    class="px-2.5 py-1 rounded-md bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs"
                  >
                    <span>🟢</span>
                    <span>Apri Valutazione</span>
                  </button>

                  <span 
                    v-else-if="!camp.is_active && camp.is_expired"
                    :title="`L'annualità è scaduta il ${formatDate(camp.end_date)}. Proroga la data di fine tramite 'Date' se desideri riaprirla.`"
                    class="px-2 py-1 text-[11px] font-semibold text-slate-400 bg-slate-50 border border-slate-200 rounded"
                  >
                    Archivio Sola Lettura
                  </span>

                  <!-- Close button (available for active or suspended) -->
                  <button
                    v-if="camp.is_active"
                    @click="confirmDeactivate(camp)"
                    title="Chiudi definitivamente la valutazione partecipativa per questo anno"
                    class="px-2.5 py-1 rounded-md bg-red-50 hover:bg-red-100 text-red-700 border border-red-300 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs"
                  >
                    <span>🔒</span>
                    <span>Chiudi</span>
                  </button>

                  <!-- Delete button (only if empty) -->
                  <button
                    v-if="camp.is_empty"
                    @click="confirmDelete(camp)"
                    title="Elimina definitivamente questa annualità perché non contiene ancora dati o schede avviate"
                    class="px-2.5 py-1 rounded-md bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-300 font-bold text-[11px] transition-all flex items-center space-x-1 shadow-2xs cursor-pointer"
                  >
                    <span>🗑️</span>
                    <span>Elimina</span>
                  </button>
                  <span
                    v-else
                    title="Non eliminabile: l'annualità contiene schede avviate o dati istruttori. Puoi sospenderla o chiuderla."
                    class="px-2 py-1 text-[10px] font-semibold text-slate-400 bg-slate-50 border border-slate-200 rounded cursor-not-allowed"
                  >
                    🔒 Protetta
                  </span>

                  <!-- Direct link to dashboard -->
                  <router-link
                    :to="{ path: '/dashboard', query: { campaign_id: camp.id } }"
                    title="Visualizza matrice e schede dipartimentali"
                    class="p-1.5 rounded-md text-slate-500 hover:text-italia-blue hover:bg-slate-100 transition-colors"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                    </svg>
                  </router-link>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Audit Log: Storico Operazioni di Controllo Annualità -->
    <div class="bg-white rounded-2xl p-5 shadow-sm border border-slate-200">
      <h3 class="text-sm font-bold text-slate-900 flex items-center space-x-2">
        <svg class="w-4 h-4 text-italia-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span>Registro Tracciabilità Operazioni Annualità (Audit Log)</span>
      </h3>
      <p class="text-xs text-slate-500 mt-0.5">
        Storico formale delle aperture, chiusure, sospensioni e riattivazioni eseguite dalla Struttura di Coordinamento.
      </p>

      <div class="mt-4 overflow-hidden border border-slate-200 rounded-xl">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="bg-slate-50 text-[10px] font-bold text-slate-500 uppercase border-b border-slate-200">
              <th class="py-2.5 px-3">Data e Ora</th>
              <th class="py-2.5 px-3">Operazione</th>
              <th class="py-2.5 px-3">Operatore</th>
              <th class="py-2.5 px-3">Dettagli Istruttori</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-[11px]">
            <tr v-if="auditLogs.length === 0">
              <td colspan="4" class="py-4 text-center text-slate-400">
                Nessuna operazione recente registrata.
              </td>
            </tr>
            <tr v-for="log in auditLogs" :key="log.id" class="hover:bg-slate-50">
              <td class="py-2.5 px-3 font-semibold text-slate-600 whitespace-nowrap">
                {{ formatDateTime(log.created_at) }}
              </td>
              <td class="py-2.5 px-3 whitespace-nowrap">
                <span 
                  class="font-extrabold uppercase text-[10px] px-2 py-0.5 rounded-full"
                  :class="getActionBadgeClass(log.action_type)"
                >
                  {{ formatActionType(log.action_type) }}
                </span>
              </td>
              <td class="py-2.5 px-3 font-bold text-slate-800">
                {{ log.user_name }}
              </td>
              <td class="py-2.5 px-3 text-slate-600">
                {{ log.description }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Conferma Sospensione Annualità -->
    <div v-if="suspendModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-amber-600 to-orange-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>⏸️</span>
            <span>Messa in Sospensione — Annualità {{ suspendModal.camp?.year }}</span>
          </h3>
          <p class="text-xs text-amber-100 mt-0.5">
            Sospensione temporanea della Valutazione Partecipativa
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Confermi di voler porre in <strong>stato di sospensione temporanea</strong> l'annualità <strong>{{ suspendModal.camp?.year }}</strong>?
          </p>

          <div class="p-3 bg-amber-50 border border-amber-200 rounded-xl text-amber-900 text-xs space-y-1">
            <div>• Le schede delle strutture partecipanti vengono temporaneamente <strong>congelate in sola consultazione</strong>.</div>
            <div>• I referenti dipartimentali visualizzeranno l'avviso di sospensione e non potranno inserire o modificare le 5 fasi.</div>
            <div>• La sospensione potrà essere <strong>revocata in qualsiasi momento</strong> dal Coordinamento cliccando su "Revoca Sospensione".</div>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="suspendModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeSuspend"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-amber-600 hover:bg-amber-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Messa in sospensione...</span>
              <span v-else>Conferma Sospensione {{ suspendModal.camp?.year }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Conferma Revoca Sospensione (Riattivazione) -->
    <div v-if="resumeModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-emerald-600 to-teal-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>▶️</span>
            <span>Revoca Sospensione — Annualità {{ resumeModal.camp?.year }}</span>
          </h3>
          <p class="text-xs text-emerald-100 mt-0.5">
            Ripristino della piena operatività per le strutture
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Confermi di voler revocare la sospensione e riattivare a pieno regime la Valutazione Partecipativa per l'annualità <strong>{{ resumeModal.camp?.year }}</strong>?
          </p>

          <div class="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-emerald-900 text-xs">
            Tutte le strutture partecipanti potranno nuovamente accedere e modificare le 5 Fasi procedimentali fino al <strong>{{ formatDate(resumeModal.camp?.end_date) }}</strong>.
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="resumeModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeResume"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Riattivazione...</span>
              <span v-else>Conferma e Riattiva {{ resumeModal.camp?.year }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Conferma Apertura Manuale Annualità -->
    <div v-if="activateModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-emerald-600 to-teal-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🟢</span>
            <span>Conferma Apertura Valutazione Partecipativa {{ activateModal.camp?.year }}</span>
          </h3>
          <p class="text-xs text-emerald-100 mt-0.5">
            Attivazione manuale della campagna di valutazione
          </p>
        </div>

        <div class="p-6 space-y-4">
          <div class="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs flex items-start space-x-2.5">
            <span class="text-base">⚠️</span>
            <div class="leading-relaxed">
              <strong>Regola di unicità:</strong> Aprendo la Valutazione Partecipativa per l'annualità 
              <strong>{{ activateModal.camp?.year }}</strong>, qualsiasi altro anno attualmente in corso verrà 
              <strong>automaticamente chiuso e archiviato in sola lettura</strong>.
            </div>
          </div>

          <p class="text-xs text-slate-700 leading-relaxed">
            I referenti delle strutture partecipanti potranno accedere alla scheda dell'annualità <strong>{{ activateModal.camp?.year }}</strong> e compilare o aggiornare le 5 fasi nel periodo <strong>{{ formatDate(activateModal.camp?.start_date) }} – {{ formatDate(activateModal.camp?.end_date) }}</strong>.
          </p>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="activateModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeActivate"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Apertura in corso...</span>
              <span v-else>Conferma e Apri Annualità {{ activateModal.camp?.year }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Conferma Chiusura Manuale Annualità -->
    <div v-if="deactivateModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-red-600 to-rose-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🔴</span>
            <span>Conferma Chiusura Valutazione Partecipativa {{ deactivateModal.camp?.year }}</span>
          </h3>
          <p class="text-xs text-rose-100 mt-0.5">
            Archiviazione in sola consultazione per tutte le strutture
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Sei sicuro di voler chiudere la Valutazione Partecipativa per l'annualità <strong>{{ deactivateModal.camp?.year }}</strong>?
          </p>

          <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl text-slate-600 text-xs space-y-1">
            <div>• Le schede di tutti i dipartimenti partecipanti passeranno in <strong>archivio storico a sola consultazione</strong>.</div>
            <div>• I referenti non potranno più apportare modifiche alle 5 fasi.</div>
            <div>• Sarà sempre possibile estrarre e scaricare la Relazione Finale e Sintesi Consolidata in formato PDF.</div>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="deactivateModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeDeactivate"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-red-600 hover:bg-red-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Chiusura in corso...</span>
              <span v-else>Conferma Chiusura Annualità {{ deactivateModal.camp?.year }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Conferma Cancellazione Annualità Vuota -->
    <div v-if="deleteModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-rose-600 to-red-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🗑️</span>
            <span>Cancellazione Annualità Vuota — {{ deleteModal.camp?.year }}</span>
          </h3>
          <p class="text-xs text-rose-100 mt-0.5">
            Operazione riservata alla Struttura di Coordinamento
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Sei sicuro di voler <strong>cancellare definitivamente</strong> l'annualità <strong>{{ deleteModal.camp?.year }}</strong>?
          </p>

          <div class="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-emerald-900 text-xs space-y-1">
            <div class="font-bold flex items-center gap-1">
              <span>✓</span>
              <span>Verifica di conformità superata:</span>
            </div>
            <div>L'annualità risulta <strong>completamente vuota</strong>: nessuna struttura ha avviato la compilazione, non sono presenti prestazioni confermate, verbali o note di coordinamento.</div>
          </div>

          <div class="p-3 bg-rose-50 border border-rose-200 rounded-xl text-rose-900 text-xs">
            L'operazione rimuoverà la campagna e le relative schede inizializzate. L'azione verrà registrata nell'Audit Log istituzionale.
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="deleteModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
            >
              Annulla
            </button>
            <button
              @click="executeDelete"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-rose-600 hover:bg-rose-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="actionLoading">Cancellazione in corso...</span>
              <span v-else>Sì, Elimina Annualità {{ deleteModal.camp?.year }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Personalizza Date Annualità -->
    <div v-if="editDatesModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-indigo-600 to-italia-dark px-6 py-4 text-white flex items-center justify-between">
          <div>
            <h3 class="text-base font-bold flex items-center gap-2">
              <span>📅</span>
              <span>Personalizza Date — Annualità {{ editDatesModal.camp?.year }}</span>
            </h3>
            <p class="text-xs text-indigo-100 mt-0.5">
              Modifica periodo di vigenza, scadenza o proroga del ciclo annuale
            </p>
          </div>
          <button
            @click="editDatesModal.show = false"
            :disabled="actionLoading"
            class="text-white/80 hover:text-white p-1 rounded-lg hover:bg-white/10"
          >
            ✕
          </button>
        </div>

        <form @submit.prevent="executeUpdateDates" class="p-6 space-y-4 text-xs">
          <div v-if="editDatesModal.error" class="p-3 bg-red-50 border border-red-200 rounded-xl text-red-800 font-semibold">
            ⚠️ {{ editDatesModal.error }}
          </div>

          <div>
            <label class="block font-bold text-slate-700 uppercase mb-1">Titolo Annualità</label>
            <input
              v-model="editDatesModal.title"
              type="text"
              required
              class="w-full text-xs font-semibold px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-900"
            />
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block font-bold text-slate-700 uppercase mb-1">Data Inizio Ciclo *</label>
              <input
                v-model="editDatesModal.start_date"
                type="date"
                required
                class="w-full text-xs font-bold px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-900"
              />
            </div>

            <div>
              <label class="block font-bold text-slate-700 uppercase mb-1">Data Fine (Chiusura Auto) *</label>
              <input
                v-model="editDatesModal.end_date"
                type="date"
                required
                :min="editDatesModal.start_date || undefined"
                class="w-full text-xs font-bold px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-900"
              />
            </div>
          </div>

          <div class="flex items-center justify-between pt-1">
            <button
              type="button"
              @click="resetEditDatesToSolarYear"
              class="text-[11px] font-bold text-italia-blue hover:underline cursor-pointer"
            >
              ↺ Ripristina anno solare (01/01/{{ editDatesModal.camp?.year }} – 31/12/{{ editDatesModal.camp?.year }})
            </button>
          </div>

          <div class="p-3 bg-indigo-50 border border-indigo-200 rounded-xl text-indigo-900 text-[11px] leading-relaxed">
            La data di fine regola sia la <strong>chiusura automatica</strong> del ciclo, sia il segnaposto <code>{data_termine}</code> nelle comunicazioni e l'intestazione della <strong>Scheda PDF</strong>. Prorogando la data di fine di un'annualità scaduta sarà possibile riaprirla nuovamente.
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              type="button"
              @click="editDatesModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
            >
              Annulla
            </button>
            <button
              type="submit"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg shadow-md transition-all flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="actionLoading">Salvataggio...</span>
              <span v-else>Salva Nuove Date</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal Wizard: Avvia Nuova Annualità -->
    <NewCampaignWizardModal
      :is-open="newCampModal.show"
      :max-existing-year="maxExistingYear"
      :campaigns="campaigns"
      @close="newCampModal.show = false"
      @campaign-created="onCampaignCreatedFromWizard"
    />

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'
import NewCampaignWizardModal from '../components/NewCampaignWizardModal.vue'

const { branding } = useBranding()

const campaigns = ref([])
const auditLogs = ref([])
const loading = ref(false)
const actionLoading = ref(false)
const successMsg = ref('')
const errorMsg = ref('')

const currentYear = new Date().getFullYear()

const todayFormatted = computed(() => {
  return new Intl.DateTimeFormat('it-IT', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  }).format(new Date())
})

const activeCampaign = computed(() => {
  return campaigns.value.find(c => c.is_active) || null
})

const maxExistingYear = computed(() => {
  return campaigns.value.length > 0 
    ? Math.max(...campaigns.value.map(c => c.year)) 
    : currentYear
})

// Modals state
const activateModal = ref({ show: false, camp: null })
const deactivateModal = ref({ show: false, camp: null })
const suspendModal = ref({ show: false, camp: null })
const resumeModal = ref({ show: false, camp: null })
const deleteModal = ref({ show: false, camp: null })
const editDatesModal = ref({
  show: false,
  camp: null,
  title: '',
  start_date: '',
  end_date: '',
  error: ''
})
const newCampModal = ref({
  show: false,
  year: currentYear + 1,
  isActive: true
})

async function fetchData() {
  loading.value = true
  try {
    const [campsRes, logsRes] = await Promise.all([
      api.getCampaigns(),
      api.getCampaignAuditLogs()
    ])
    campaigns.value = campsRes
    auditLogs.value = logsRes
  } catch (err) {
    errorMsg.value = err.message || 'Errore nel caricamento dei dati delle annualità'
  } finally {
    loading.value = false
  }
}

function formatDate(isoStr) {
  if (!isoStr) return ''
  const parts = isoStr.split('-')
  if (parts.length === 3) return `${parts[2]}/${parts[1]}/${parts[0]}`
  return isoStr
}

function formatDateTime(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  return d.toLocaleString('it-IT', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function isFuture(camp) {
  if (!camp.start_date) return false
  const todayStr = new Date().toISOString().slice(0, 10)
  return camp.start_date > todayStr
}

function isStandardSolarPeriod(camp) {
  if (!camp?.start_date || !camp?.end_date || !camp?.year) return true
  return camp.start_date === `${camp.year}-01-01` && camp.end_date === `${camp.year}-12-31`
}

function openEditDatesModal(camp) {
  editDatesModal.value = {
    show: true,
    camp,
    title: camp.title || `Valutazione Partecipativa ${camp.year}`,
    start_date: camp.start_date || `${camp.year}-01-01`,
    end_date: camp.end_date || `${camp.year}-12-31`,
    error: ''
  }
}

function resetEditDatesToSolarYear() {
  if (!editDatesModal.value.camp) return
  const yr = editDatesModal.value.camp.year
  editDatesModal.value.start_date = `${yr}-01-01`
  editDatesModal.value.end_date = `${yr}-12-31`
  editDatesModal.value.error = ''
}

async function executeUpdateDates() {
  if (!editDatesModal.value.camp) return
  editDatesModal.value.error = ''
  if (!editDatesModal.value.start_date || !editDatesModal.value.end_date) {
    editDatesModal.value.error = 'Entrambe le date sono obbligatorie.'
    return
  }
  if (editDatesModal.value.start_date > editDatesModal.value.end_date) {
    editDatesModal.value.error = 'La data di inizio non può essere successiva alla data di fine.'
    return
  }
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    const camp = editDatesModal.value.camp
    await api.updateCampaign(camp.id, {
      title: editDatesModal.value.title.trim(),
      start_date: editDatesModal.value.start_date,
      end_date: editDatesModal.value.end_date
    })
    successMsg.value = `Periodo dell'annualità ${camp.year} aggiornato al ${formatDate(editDatesModal.value.start_date)} – ${formatDate(editDatesModal.value.end_date)}.`
    editDatesModal.value.show = false
    await fetchData()
  } catch (err) {
    editDatesModal.value.error = err.message || "Errore durante l'aggiornamento delle date"
  } finally {
    actionLoading.value = false
  }
}

function confirmActivate(camp) {
  activateModal.value = { show: true, camp }
}

async function executeActivate() {
  if (!activateModal.value.camp) return
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.activateCampaign(activateModal.value.camp.id)
    successMsg.value = `Annualità ${activateModal.value.camp.year} aperta con successo. Ogni altra annualità è stata archiviata.`
    activateModal.value.show = false
    await fetchData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'apertura dell\'annualità'
  } finally {
    actionLoading.value = false
  }
}

function confirmDeactivate(camp) {
  deactivateModal.value = { show: true, camp }
}

async function executeDeactivate() {
  if (!deactivateModal.value.camp) return
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.deactivateCampaign(deactivateModal.value.camp.id)
    successMsg.value = `Annualità ${deactivateModal.value.camp.year} chiusa con successo e archiviata in sola lettura.`
    deactivateModal.value.show = false
    await fetchData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante la chiusura dell\'annualità'
  } finally {
    actionLoading.value = false
  }
}

function confirmSuspend(camp) {
  suspendModal.value = { show: true, camp }
}

async function executeSuspend() {
  if (!suspendModal.value.camp) return
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.suspendCampaign(suspendModal.value.camp.id)
    successMsg.value = `Annualità ${suspendModal.value.camp.year} posta in sospensione temporanea.`
    suspendModal.value.show = false
    await fetchData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante la messa in sospensione'
  } finally {
    actionLoading.value = false
  }
}

function confirmResume(camp) {
  resumeModal.value = { show: true, camp }
}

async function executeResume() {
  if (!resumeModal.value.camp) return
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.resumeCampaign(resumeModal.value.camp.id)
    successMsg.value = `Sospensione revocata con successo per l'annualità ${resumeModal.value.camp.year}. Ripristinata la piena operatività.`
    resumeModal.value.show = false
    await fetchData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante la revoca della sospensione'
  } finally {
    actionLoading.value = false
  }
}

function confirmDelete(camp) {
  deleteModal.value = { show: true, camp }
}

async function executeDelete() {
  if (!deleteModal.value.camp) return
  actionLoading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    const yr = deleteModal.value.camp.year
    await api.deleteCampaign(deleteModal.value.camp.id)
    successMsg.value = `Annualità vuota ${yr} eliminata con successo.`
    deleteModal.value.show = false
    await fetchData()
  } catch (err) {
    errorMsg.value = err.message || "Errore durante l'eliminazione dell'annualità"
  } finally {
    actionLoading.value = false
  }
}

function openNewCampaignModal() {
  newCampModal.value.show = true
}

function onCampaignCreatedFromWizard(newCamp) {
  newCampModal.value.show = false
  successMsg.value = `Annualità ${newCamp.year} inizializzata e avviata con successo tramite procedura guidata!`
  fetchData()
}

function formatActionType(action) {
  const map = {
    'APERTURA_ANNUALITA': 'Apertura Manuale',
    'CHIUSURA_ANNUALITA': 'Chiusura Manuale',
    'SOSPENSIONE_ANNUALITA': 'Messa in Sospensione',
    'RIATTIVAZIONE_ANNUALITA': 'Revoca Sospensione',
    'MODIFICA_DATE_ANNUALITA': 'Modifica Date / Periodo',
    'NUOVA_ANNUALITA': 'Nuova Annualità',
    'CANCELLAZIONE_ANNUALITA': 'Cancellazione Annualità Vuota'
  }
  return map[action] || action
}

function getActionBadgeClass(action) {
  if (action === 'APERTURA_ANNUALITA') return 'bg-emerald-100 text-emerald-800'
  if (action === 'SOSPENSIONE_ANNUALITA') return 'bg-amber-100 text-amber-900 border border-amber-300'
  if (action === 'RIATTIVAZIONE_ANNUALITA') return 'bg-teal-100 text-teal-800'
  if (action === 'MODIFICA_DATE_ANNUALITA') return 'bg-indigo-100 text-indigo-800 border border-indigo-200'
  if (action === 'CHIUSURA_ANNUALITA') return 'bg-slate-200 text-slate-800'
  if (action === 'NUOVA_ANNUALITA') return 'bg-sky-100 text-sky-800'
  if (action === 'CANCELLAZIONE_ANNUALITA') return 'bg-rose-100 text-rose-800 border border-rose-300'
  return 'bg-slate-100 text-slate-700'
}

onMounted(() => {
  fetchData()
})
</script>
