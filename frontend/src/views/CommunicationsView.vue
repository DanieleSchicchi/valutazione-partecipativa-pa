<template>
  <div class="space-y-6">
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
          <h2 class="text-2xl font-black text-italia-dark tracking-tight flex items-center gap-3">
            <span>Modelli & Comunicazioni Istituzionali</span>
            <span class="text-xs px-2.5 py-1 rounded-full bg-blue-100 text-italia-blue font-bold tracking-normal">
              Anno {{ activeCampaign ? activeCampaign.year : currentCalendarYear }}
            </span>
          </h2>
          <p class="text-sm text-slate-600 mt-1 max-w-4xl">
            Genera e invia avvisi e comunicazioni ufficiali alle <strong>strutture</strong> selezionate.
            I messaggi vengono precompilati automaticamente con l'anagrafica di tutti i referenti di ciascuna struttura,
            la prestazione comunicata, il termine ultimo perentorio e lo stato delle 5 fasi del ciclo in corso.
          </p>
        </div>

        <div class="flex items-center gap-2 self-start md:self-center shrink-0">
          <button
            @click="openCreateTemplateModal"
            class="px-4 py-2.5 rounded-xl bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-2 cursor-pointer"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            <span>+ Crea Nuovo Template</span>
          </button>
        </div>
      </div>

      <!-- Quick KPI Counters -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-3 mt-6 pt-6 border-t border-slate-100">
        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Annualità in Corso</div>
          <div class="text-xl font-black text-italia-dark mt-0.5">
            {{ activeCampaign ? activeCampaign.year : currentCalendarYear }}
          </div>
          <div class="text-[10px] text-slate-500 mt-0.5">Termine: {{ formatShortDate(activeCampaign?.end_date) }}</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Strutture Partecipanti</div>
          <div class="text-xl font-black text-italia-blue mt-0.5">{{ structures.length }}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">{{ totalReferentsCount }} referenti censiti in totale</div>
        </div>

        <div class="bg-blue-50/70 p-3.5 rounded-xl border border-blue-200">
          <div class="text-[10px] font-bold text-italia-dark uppercase tracking-wider">Strutture Selezionate</div>
          <div class="text-xl font-black text-italia-blue mt-0.5">{{ selectedStructureIds.length }} su {{ filteredStructures.length }}</div>
          <div class="text-[10px] text-blue-700 mt-0.5">{{ selectedReferentsCount }} destinatari da raggiungere</div>
        </div>

        <div class="bg-amber-50/70 p-3.5 rounded-xl border border-amber-200">
          <div class="text-[10px] font-bold text-amber-800 uppercase tracking-wider">Prestazione non indicata</div>
          <div class="text-xl font-black text-amber-900 mt-0.5">{{ missingServiceStructuresCount }}</div>
          <div class="text-[10px] text-amber-700 mt-0.5">Strutture da sollecitare per Fase 1</div>
        </div>
      </div>
    </div>

    <!-- Main Navigation Tabs -->
    <div class="flex items-center space-x-2 border-b border-slate-200 bg-white px-4 rounded-xl shadow-xs">
      <button
        @click="activeTab = 'dispatch'"
        class="py-3 px-4 text-xs font-bold border-b-2 flex items-center space-x-2 transition-colors cursor-pointer"
        :class="activeTab === 'dispatch' ? 'border-italia-blue text-italia-blue' : 'border-transparent text-slate-500 hover:text-slate-800'"
      >
        <span>✉️ Invio Comunicazioni per Struttura</span>
        <span class="bg-blue-100 text-italia-blue text-[10px] px-2 py-0.5 rounded-full font-bold">
          {{ selectedStructureIds.length }} selezionate
        </span>
      </button>

      <button
        @click="activeTab = 'templates'"
        class="py-3 px-4 text-xs font-bold border-b-2 flex items-center space-x-2 transition-colors cursor-pointer"
        :class="activeTab === 'templates' ? 'border-italia-blue text-italia-blue' : 'border-transparent text-slate-500 hover:text-slate-800'"
      >
        <span>📝 Catalogo & Creazione Template</span>
        <span class="bg-slate-100 text-slate-700 text-[10px] px-2 py-0.5 rounded-full font-bold">
          {{ templates.length }} modelli
        </span>
      </button>
    </div>

    <!-- ============================================================== -->
    <!-- TAB 1: INVIO COMUNICAZIONI PER STRUTTURA                        -->
    <!-- ============================================================== -->
    <div v-if="activeTab === 'dispatch'" class="space-y-6">

      <!-- Focused Single-Referent Mode Banner (when ?user_id= is provided) -->
      <div
        v-if="focusedReferent"
        class="bg-gradient-to-r from-blue-50 to-indigo-50 p-4 rounded-2xl border-2 border-italia-blue shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3"
      >
        <div class="flex items-start space-x-3">
          <span class="text-2xl">🎯</span>
          <div>
            <div class="text-[10px] font-black uppercase tracking-wider text-italia-blue">
              Modalità Invio Diretto al Singolo Referente
            </div>
            <div class="text-sm font-black text-slate-900">
              {{ focusedReferent.referent.full_name }}
              <span class="font-mono text-xs font-bold text-italia-blue">({{ focusedReferent.referent.email }})</span>
            </div>
            <div class="text-xs text-slate-600">
              Struttura: <strong>{{ focusedReferent.structure.department_name }}</strong> [{{ focusedReferent.structure.department_code }}]
              — Tutti i segnaposto vengono precompilati esclusivamente con i dati di questo referente.
            </div>
          </div>
        </div>

        <button
          @click="clearFocusedReferent"
          class="px-3.5 py-2 rounded-xl bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 text-xs font-bold shrink-0 cursor-pointer"
        >
          ← Mostra tutte le strutture
        </button>
      </div>

      <!-- 1. TEMPLATE SELECTOR VIA DROPDOWN + PREVIEW PANE -->
      <div class="bg-white p-5 rounded-2xl shadow-sm border border-slate-200">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div class="flex-1 max-w-2xl">
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5 flex items-center gap-2">
              <span>Seleziona il Template da inviare:</span>
              <span class="text-slate-400 font-normal">({{ templates.length }} modelli disponibili)</span>
            </label>

            <!-- Dropdown Select -->
            <div class="relative">
              <select
                v-model="selectedTemplateId"
                @change="onTemplateDropdownChange"
                class="w-full text-sm font-bold text-slate-800 px-4 py-3 rounded-xl border-2 border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue transition-colors cursor-pointer"
              >
                <optgroup label="── Modelli Istituzionali di Sistema ──">
                  <option
                    v-for="tmpl in defaultTemplates"
                    :key="tmpl.id"
                    :value="tmpl.id"
                  >
                    {{ tmpl.title }} ({{ getCategoryLabel(tmpl.category) }})
                  </option>
                </optgroup>

                <optgroup v-if="customTemplates.length > 0" label="── Modelli Personalizzati ──">
                  <option
                    v-for="tmpl in customTemplates"
                    :key="tmpl.id"
                    :value="tmpl.id"
                  >
                    ★ {{ tmpl.title }} ({{ getCategoryLabel(tmpl.category) }})
                  </option>
                </optgroup>
              </select>
            </div>
          </div>

          <!-- Actions next to dropdown -->
          <div class="flex items-center gap-2.5 shrink-0 self-end md:self-center pt-2 md:pt-4">
            <span
              v-if="selectedTemplate"
              class="text-[10px] font-bold px-2.5 py-1 rounded-full uppercase tracking-wider"
              :class="getCategoryBadgeClass(selectedTemplate.category)"
            >
              {{ getCategoryLabel(selectedTemplate.category) }}
            </span>

            <button
              v-if="selectedTemplate && !selectedTemplate.is_default"
              @click="openEditTemplateModal(selectedTemplate)"
              class="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold transition-colors flex items-center space-x-1 cursor-pointer"
              title="Modifica questo template personalizzato"
            >
              <span>✏️ Modifica Template</span>
            </button>

            <button
              @click="isTemplatePreviewOpen = !isTemplatePreviewOpen"
              class="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold transition-colors flex items-center space-x-1 cursor-pointer"
            >
              <span>{{ isTemplatePreviewOpen ? '▲ Nascondi Modello Base' : '👁️ Mostra Modello Base' }}</span>
            </button>
          </div>
        </div>

        <!-- Template Base Preview Accordion -->
        <div v-if="isTemplatePreviewOpen && selectedTemplate" class="mt-4 pt-4 border-t border-slate-100 space-y-3 animate-fade-in">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-slate-500 uppercase tracking-wider">
              Anteprima Struttura del Modello Base (con Segnaposto)
            </span>
            <span class="text-[11px] text-slate-400 font-mono">Codice: {{ selectedTemplate.code || 'ID ' + selectedTemplate.id }}</span>
          </div>

          <div class="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <div class="text-xs font-bold text-slate-700 font-mono">
              <span class="text-slate-400 uppercase font-semibold">Oggetto:</span> {{ selectedTemplate.subject }}
            </div>
          </div>

          <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200 text-xs font-mono text-slate-700 leading-relaxed whitespace-pre-line max-h-48 overflow-y-auto">
            {{ selectedTemplate.body }}
          </div>
        </div>
      </div>

      <!-- 2. STRUTTURE SELECTION & BATCH DISPATCH TOOLBAR -->
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 space-y-3">
        <!-- Quick selection presets & Search -->
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          <div class="flex items-center gap-2 flex-wrap text-xs">
            <span class="font-bold text-slate-500 uppercase tracking-wider text-[11px]">Seleziona per Struttura:</span>
            
            <button
              @click="selectAllStructures"
              class="px-2.5 py-1.5 rounded-lg border text-xs font-bold transition-colors cursor-pointer"
              :class="isAllSelected ? 'bg-italia-blue text-white border-italia-blue' : 'bg-slate-50 hover:bg-slate-100 text-slate-700 border-slate-300'"
            >
              ✓ Tutte ({{ filteredStructures.length }})
            </button>

            <button
              @click="selectMissingServiceStructures"
              class="px-2.5 py-1.5 rounded-lg border text-xs font-bold transition-colors cursor-pointer"
              :class="isMissingServiceSelected ? 'bg-amber-600 text-white border-amber-600' : 'bg-amber-50 hover:bg-amber-100 text-amber-900 border-amber-300'"
              title="Seleziona solo le strutture che non hanno ancora comunicato la prestazione (Fase 1)"
            >
              ⚠️ Prestazione Mancante ({{ missingServiceStructuresCount }})
            </button>

            <button
              @click="selectIncompletePhasesStructures"
              class="px-2.5 py-1.5 rounded-lg border text-xs font-bold transition-colors cursor-pointer"
              :class="isIncompleteSelected ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-indigo-50 hover:bg-indigo-100 text-indigo-900 border-indigo-300'"
              title="Seleziona solo le strutture con iter non completato (< 100%)"
            >
              📉 Fasi Incomplete ({{ incompletePhasesStructuresCount }})
            </button>

            <button
              @click="deselectAllStructures"
              class="px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 text-xs font-semibold border border-slate-200 transition-colors cursor-pointer"
            >
              ✕ Deseleziona Tutte
            </button>
          </div>

          <!-- Free text filter -->
          <div class="w-full lg:w-72 relative">
            <input
              v-model="searchStructure"
              type="text"
              placeholder="Filtra strutture o referenti..."
              class="w-full text-xs pl-8 pr-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
            <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
          </div>
        </div>

        <!-- Global Batch Action Bar for Selected Structures -->
        <div class="pt-3 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-blue-50/60 p-3 rounded-xl border border-blue-200">
          <div class="flex items-center gap-2">
            <span class="text-xs font-black text-italia-dark">
              {{ selectedStructureIds.length }} strutture selezionate
            </span>
            <span class="text-slate-400">•</span>
            <span class="text-xs font-bold text-italia-blue">
              {{ selectedReferentsCount }} referenti destinatari
            </span>
          </div>

          <div class="flex items-center gap-2 flex-wrap">
            <button
              @click="copySelectedEmails"
              :disabled="selectedStructureIds.length === 0"
              class="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-100 text-slate-700 text-xs font-bold border border-slate-300 transition-colors flex items-center space-x-1.5 shadow-xs cursor-pointer disabled:opacity-50"
              title="Copia tutte le email dei referenti delle strutture selezionate"
            >
              <span>📋 Copia Email ({{ selectedReferentsCount }})</span>
            </button>

            <a
              :href="cumulativeMailtoUrl"
              class="px-4 py-2 rounded-xl bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-1.5"
              :class="selectedStructureIds.length === 0 ? 'pointer-events-none opacity-50' : ''"
              :title="singleTargetMode ? 'Apre il client email con tutti i segnaposto compilati per il destinatario selezionato' : 'Apre il client email con tutti i referenti in CCN (BCC)'"
            >
              <span v-if="focusedReferent">✉️ Invia Email a {{ focusedReferent.referent.full_name }}</span>
              <span v-else-if="selectedStructureIds.length === 1">✉️ Invia alla Struttura Selezionata ({{ selectedReferentsCount }} Dest.)</span>
              <span v-else>✉️ Invia Cumulativa in CCN ({{ selectedReferentsCount }} Destinatari)</span>
            </a>
          </div>
        </div>

        <!-- Warning & Preview when multi-structure cumulative BCC is active and template uses per-structure placeholders -->
        <div
          v-if="!focusedReferent && selectedStructureIds.length > 1 && templateHasStructurePlaceholders"
          class="p-3 bg-amber-50 border border-amber-200 rounded-xl text-[11px] text-amber-900 space-y-2"
        >
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <strong>⚠️ Nota sui segnaposto nell'invio cumulativo multi-struttura:</strong>
              il modello selezionato contiene segnaposto specifici per singolo dipartimento/referente (es. <code>{dipartimento}</code>, <code>{nome_referente}</code>, <code>{prestazione_scelta}</code>).
              Nell'email cumulativa unica in CCN verranno sostituiti con diciture collettive; per inviare il messaggio con i <strong>dati reali personalizzati</strong>, usa i pulsanti <strong>"✉️ Invia a questa Struttura"</strong> o <strong>"✉️"</strong> sul singolo referente qui sotto.
            </div>
            <button
              type="button"
              @click="showCumulativePreview = !showCumulativePreview"
              class="px-2.5 py-1 rounded-lg bg-white hover:bg-amber-100 border border-amber-300 text-amber-900 font-bold shrink-0 cursor-pointer"
            >
              {{ showCumulativePreview ? 'Nascondi anteprima CCN' : '👁️ Anteprima Email CCN' }}
            </button>
          </div>
          <div v-if="showCumulativePreview" class="bg-white p-3 rounded-lg border border-amber-200 space-y-1.5 text-slate-700">
            <div class="font-mono font-bold text-slate-900">Oggetto: {{ cumulativePreview.subject }}</div>
            <div class="whitespace-pre-line leading-relaxed">{{ cumulativePreview.body }}</div>
          </div>
        </div>
      </div>

      <!-- 3. STRUCTURES LIST WITH PRECOMPILED PREVIEW PER STRUCTURE -->
      <div class="space-y-4">
        <div
          v-for="s in filteredStructures"
          :key="s.department_id"
          class="bg-white rounded-2xl shadow-sm border transition-all overflow-hidden"
          :class="isStructureSelected(s.department_id) ? 'border-italia-blue shadow-md ring-1 ring-blue-200' : 'border-slate-200 hover:border-slate-300'"
        >
          <!-- Structure Header Row -->
          <div class="p-4 sm:p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4 bg-slate-50/60 border-b border-slate-100">
            <div class="flex items-start gap-3.5 flex-1">
              <!-- Checkbox selection -->
              <input
                type="checkbox"
                :checked="isStructureSelected(s.department_id)"
                @change="toggleStructureSelection(s.department_id)"
                class="w-4 h-4 rounded text-italia-blue focus:ring-italia-blue border-slate-300 mt-1 cursor-pointer"
              />

              <div class="space-y-1 flex-1">
                <div class="flex items-center gap-2 flex-wrap">
                  <span class="text-xs font-mono font-bold px-2 py-0.5 rounded bg-slate-200/80 text-slate-800">
                    {{ s.department_code }}
                  </span>
                  <h3 class="text-sm font-black text-italia-dark">
                    {{ s.department_name }}
                  </h3>
                  <span
                    v-if="s.referents_count > 0"
                    class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300"
                  >
                    👥 {{ s.referents_count }} {{ s.referents_count === 1 ? 'Referente' : 'Referenti' }}
                  </span>
                  <span
                    v-else
                    class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-300"
                    title="Nessun referente nominato nell'anagrafica; verrà utilizzata l'email della struttura"
                  >
                    ✉️ Email istituzionale
                  </span>
                </div>

                <!-- Referents Roster on the Structure -->
                <div class="text-xs text-slate-600 flex flex-wrap items-center gap-x-2.5 gap-y-1.5 pt-1">
                  <span class="text-slate-400 font-semibold text-[11px]">Destinatari:</span>
                  <div
                    v-for="(refItem, rIdx) in s.referents"
                    :key="refItem.id"
                    class="flex items-center gap-1.5 bg-white px-2 py-0.5 rounded border text-[11px]"
                    :class="focusedReferent && focusedReferent.referent.id === refItem.id ? 'border-italia-blue bg-blue-50 ring-1 ring-italia-blue' : 'border-slate-200'"
                  >
                    <span class="font-bold text-slate-800">{{ refItem.full_name }}</span>
                    <a
                      :href="getMailtoForReferent(s, refItem)"
                      :title="`Invia email precompilata direttamente a ${refItem.full_name} (${refItem.email})`"
                      class="text-italia-blue font-mono hover:underline flex items-center gap-1"
                    >
                      <span>({{ refItem.email }})</span>
                      <span class="px-1 py-0.2 rounded bg-blue-50 border border-blue-200 text-[10px] font-sans font-bold">✉️</span>
                    </a>
                    <span v-if="refItem.phone" class="text-slate-400 font-mono text-[10px]">
                      • Tel. {{ refItem.phone }}
                    </span>
                  </div>

                  <div v-if="s.referents.length === 0" class="text-[11px] font-mono text-slate-600 italic">
                    {{ s.department_email || 'Nessuna email registrata' }}
                  </div>
                </div>
              </div>
            </div>

            <!-- Structure Status & Actions -->
            <div class="flex items-center gap-3 shrink-0 self-end lg:self-center">
              <div class="text-right hidden sm:block">
                <div class="text-xs font-bold text-slate-900 truncate max-w-xs" :title="s.service_name || 'Non ancora comunicata'">
                  {{ s.service_name || '⚠️ Prestazione non comunicata' }}
                </div>
                <div class="text-[10px] text-slate-500 mt-0.5">
                  Iter: <strong>{{ s.progress_percentage }}%</strong> • {{ s.evaluation_status }}
                </div>
              </div>

              <div class="flex items-center gap-1.5">
                <button
                  @click="copyStructureMessage(s)"
                  class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-slate-100 text-slate-700 text-xs font-bold border border-slate-300 transition-colors flex items-center space-x-1 cursor-pointer"
                  title="Copia testo precompilato specifico per questa struttura"
                >
                  <span>📋 Copia Testo</span>
                </button>

                <a
                  :href="getMailtoForStructure(s)"
                  class="px-3.5 py-1.5 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold transition-all shadow-xs flex items-center space-x-1.5"
                  :title="focusedReferent ? `Apre client email per ${focusedReferent.referent.full_name}` : 'Apre client email indirizzato a tutti i referenti di questa struttura'"
                >
                  <span>{{ focusedReferent ? `✉️ Invia a ${focusedReferent.referent.full_name}` : '✉️ Invia a questa Struttura' }}</span>
                </a>
              </div>
            </div>
          </div>

          <!-- Precompiled Message Preview for This Structure -->
          <div class="p-4 sm:p-5 bg-white space-y-3">
            <div class="flex items-center justify-between text-[11px] font-bold text-slate-500 uppercase tracking-wider">
              <span>Oggetto: <span class="text-slate-800 font-mono normal-case">{{ getPrecompiledSubjectForStructure(s) }}</span></span>
              <span class="text-emerald-700 font-normal">● Dati della struttura precompilati</span>
            </div>

            <div class="bg-slate-50/70 p-3.5 rounded-xl border border-slate-200 text-xs font-sans text-slate-700 leading-relaxed whitespace-pre-line">
              {{ getPrecompiledBodyForStructure(s) }}
            </div>
          </div>
        </div>

        <div v-if="filteredStructures.length === 0" class="p-12 text-center bg-white rounded-2xl border border-slate-200 text-xs text-slate-400">
          Nessuna struttura corrisponde ai criteri di ricerca.
        </div>
      </div>
    </div>

    <!-- ============================================================== -->
    <!-- TAB 2: GESTIONE & CREAZIONE TEMPLATE                            -->
    <!-- ============================================================== -->
    <div v-if="activeTab === 'templates'" class="space-y-6">
      <div class="bg-white p-5 rounded-2xl shadow-sm border border-slate-200">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <h3 class="text-lg font-black text-italia-dark">Catalogo Modelli di Comunicazione</h3>
            <p class="text-xs text-slate-500 mt-0.5">
              Crea nuovi template personalizzati o modifica quelli esistenti per avvisare le strutture nelle varie fasi del ciclo.
            </p>
          </div>

          <div class="flex items-center gap-2">
            <button
              @click="openCreateTemplateModal"
              class="px-4 py-2 rounded-xl bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-1.5 cursor-pointer"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
              </svg>
              <span>+ Crea Nuovo Template</span>
            </button>
          </div>
        </div>

        <!-- Template Cards Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mt-5">
          <div
            v-for="tmpl in templates"
            :key="tmpl.id"
            class="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs hover:shadow-md transition-all flex flex-col justify-between"
          >
            <div>
              <div class="flex items-center justify-between gap-2 mb-2">
                <span 
                  class="text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider"
                  :class="getCategoryBadgeClass(tmpl.category)"
                >
                  {{ getCategoryLabel(tmpl.category) }}
                </span>
                <span 
                  v-if="tmpl.is_default" 
                  class="text-[9px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-1.5 py-0.5 rounded"
                >
                  Istituzionale
                </span>
                <span 
                  v-else 
                  class="text-[9px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 px-1.5 py-0.5 rounded"
                >
                  Personalizzato
                </span>
              </div>

              <h4 class="text-sm font-bold text-slate-900 leading-snug mb-1">
                {{ tmpl.title }}
              </h4>
              <div class="text-[11px] font-mono text-slate-500 mb-2 truncate" :title="tmpl.subject">
                Oggetto: {{ tmpl.subject }}
              </div>
              <div class="bg-slate-50 p-3 rounded-xl border border-slate-200/70 text-[11px] text-slate-600 line-clamp-4 font-mono leading-relaxed whitespace-pre-line">
                {{ tmpl.body }}
              </div>
            </div>

            <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
              <button
                @click="useTemplateForDispatch(tmpl)"
                class="font-bold text-italia-blue hover:underline flex items-center space-x-1 cursor-pointer"
              >
                <span>✉️ Seleziona per invio alle strutture →</span>
              </button>

              <div class="flex items-center gap-1.5">
                <button
                  @click="openEditTemplateModal(tmpl)"
                  class="p-1.5 text-slate-500 hover:text-italia-blue hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
                  title="Modifica modello"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
                  </svg>
                </button>

                <button
                  v-if="!tmpl.is_default"
                  @click="deleteTemplate(tmpl)"
                  class="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors cursor-pointer"
                  title="Elimina modello personalizzato"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ============================================================== -->
    <!-- MODAL: CREAZIONE & MODIFICA TEMPLATE                            -->
    <!-- ============================================================== -->
    <div
      v-if="isTemplateModalOpen"
      class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4"
    >
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-3xl w-full p-6 animate-scale-up max-h-[90vh] flex flex-col">
        <!-- Modal Header -->
        <div class="flex items-center justify-between pb-3 border-b border-slate-200">
          <div>
            <div class="text-[10px] font-bold uppercase tracking-wider text-italia-blue">
              {{ editingTemplateId ? 'Modifica Modello' : 'Nuovo Modello di Comunicazione' }}
            </div>
            <h3 class="text-lg font-black text-italia-dark">
              {{ editingTemplateId ? 'Modifica Template' : 'Crea Nuovo Template per le Strutture' }}
            </h3>
          </div>
          <button
            @click="isTemplateModalOpen = false"
            class="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg transition-colors cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- Modal Body Form -->
        <div class="overflow-y-auto flex-1 py-4 space-y-4">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">Titolo Modello *</label>
              <input
                v-model="templateForm.title"
                type="text"
                placeholder="es. Sollecito Consegna Relazione Finale"
                class="w-full text-xs p-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
              />
            </div>

            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">Categoria / Fase</label>
              <select
                v-model="templateForm.category"
                class="w-full text-xs p-2.5 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
              >
                <option value="FASE_1">Fase 1 - Prestazione Scelta</option>
                <option value="FASE_2">Fase 2 - Mapping Stakeholders</option>
                <option value="FASE_3">Fase 3 - Focus Group</option>
                <option value="FASE_4">Fase 4 - Miglioramenti</option>
                <option value="FASE_5">Fase 5 - Customer Satisfaction (Questionari)</option>
                <option value="SCADENZE">Scadenze & Termini Perentori</option>
                <option value="GENERALE">Comunicazione Generale</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Oggetto dell'email *</label>
            <input
              ref="subjectInputRef"
              v-model="templateForm.subject"
              @focus="lastFocusedField = 'subject'"
              type="text"
              placeholder="es. [Valutazione Partecipativa {anno_campagna}] Avviso per {dipartimento}"
              class="w-full text-xs p-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <!-- Segnaposto / Placeholders Palette -->
          <div class="bg-blue-50/70 p-3 rounded-xl border border-blue-200">
            <div class="text-[11px] font-bold text-italia-dark mb-1.5 flex items-center justify-between">
              <span>🏷️ Inserisci Segnaposto Dinamici in {{ lastFocusedField === 'subject' ? "Oggetto" : "Testo" }} (click per aggiungere):</span>
              <span class="text-[10px] text-blue-700 font-normal">Vengono sostituiti automaticamente per ciascuna struttura</span>
            </div>
            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="tag in availableTags"
                :key="tag.code"
                type="button"
                @click="insertTag(tag.code)"
                :title="tag.desc"
                class="text-[10px] px-2 py-1 rounded bg-white hover:bg-blue-100 text-italia-blue border border-blue-200 font-mono transition-colors shadow-xs cursor-pointer"
              >
                + {{ tag.code }}
              </button>
            </div>
          </div>

          <!-- Body Textarea -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-bold text-slate-700">Testo del Messaggio *</label>
              <span class="text-[11px] text-slate-400">Supporta testo formattato e segnaposto dinamici</span>
            </div>
            <textarea
              ref="bodyTextareaRef"
              v-model="templateForm.body"
              @focus="lastFocusedField = 'body'"
              rows="10"
              placeholder="Gentile Referente,&#10;in qualità di referente per il {dipartimento}..."
              class="w-full text-xs p-3 rounded-xl border border-slate-300 font-sans focus:outline-none focus:ring-2 focus:ring-italia-blue leading-relaxed"
            ></textarea>
          </div>

          <!-- Live Sample Preview Accordion -->
          <details class="bg-slate-50 p-3 rounded-xl border border-slate-200 text-xs group">
            <summary class="font-bold text-slate-700 cursor-pointer flex items-center justify-between">
              <span>🔍 Anteprima con dati di esempio in tempo reale</span>
              <span class="text-italia-blue text-[11px] group-open:rotate-180 transition-transform">▼</span>
            </summary>
            <div class="mt-3 pt-3 border-t border-slate-200 space-y-2">
              <div class="font-mono text-xs font-bold text-slate-900 bg-white p-2 rounded border border-slate-200">
                Oggetto: {{ sampleLiveSubject }}
              </div>
              <div class="bg-white p-3 rounded border border-slate-200 whitespace-pre-line text-xs font-sans text-slate-700 leading-relaxed">
                {{ sampleLiveBody }}
              </div>
            </div>
          </details>
        </div>

        <!-- Modal Actions -->
        <div class="pt-3 border-t border-slate-200 flex items-center justify-end gap-2">
          <button
            @click="isTemplateModalOpen = false"
            class="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold transition-colors cursor-pointer"
          >
            Annulla
          </button>
          <button
            @click="saveTemplate"
            :disabled="isSavingTemplate"
            class="px-5 py-2 rounded-xl bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
          >
            <span>{{ editingTemplateId ? 'Aggiorna Template' : 'Salva e Seleziona per Invio' }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Notification Toast / Feedback -->
    <div
      v-if="toastMessage"
      class="fixed bottom-5 right-5 z-50 bg-slate-900 text-white px-4 py-2.5 rounded-xl shadow-xl text-xs font-bold flex items-center space-x-2 animate-fade-in"
    >
      <span>✓</span>
      <span>{{ toastMessage }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'

const route = useRoute()
const router = useRouter()
const { branding } = useBranding()

// Active tab
const activeTab = ref('dispatch') // 'dispatch' | 'templates'

// Campaign and templates
const activeCampaign = ref(null)
const templates = ref([])
const selectedTemplateId = ref(null)
const isTemplatePreviewOpen = ref(true)

// Structures data
const structures = ref([])
const selectedStructureIds = ref([])
const searchStructure = ref('')
const showCumulativePreview = ref(false)
const focusedUserId = ref(null)

// Toast
const toastMessage = ref('')

// Template creation / edit modal
const isTemplateModalOpen = ref(false)
const editingTemplateId = ref(null)
const isSavingTemplate = ref(false)
const subjectInputRef = ref(null)
const bodyTextareaRef = ref(null)
const lastFocusedField = ref('body')
const templateForm = ref({
  title: '',
  category: 'GENERALE',
  subject: '',
  body: ''
})

const currentCalendarYear = new Date().getFullYear()
const platformOrigin = computed(() => (
  typeof window !== 'undefined' && window.location?.origin
    ? window.location.origin
    : (branding.platform_url || 'http://localhost:8005')
))

// Available Dynamic Placeholders
const availableTags = [
  { code: '{ente}', desc: 'Denominazione dell\'Ente / Amministrazione' },
  { code: '{dipartimento}', desc: 'Denominazione dipartimento / struttura' },
  { code: '{codice_struttura}', desc: 'Codice struttura (es. AFFARI_GEN, SERVIZI_CITT)' },
  { code: '{email_struttura}', desc: 'Email istituzionale del dipartimento' },
  { code: '{nome_referente}', desc: 'Nome del/dei referente/i della struttura' },
  { code: '{email_referente}', desc: 'Email del/dei referente/i' },
  { code: '{telefono_referente}', desc: 'Telefono del/dei referente/i' },
  { code: '{qualifica_referente}', desc: 'Ruolo o qualifica dei referenti' },
  { code: '{anno_campagna}', desc: `Anno in corso (es. ${currentCalendarYear})` },
  { code: '{titolo_campagna}', desc: `Titolo campagna (es. Valutazione Partecipativa ${currentCalendarYear})` },
  { code: '{data_termine}', desc: `Data termine ultimo (es. 31/12/${currentCalendarYear})` },
  { code: '{prestazione_scelta}', desc: 'Nome prestazione comunicata' },
  { code: '{stato_prestazione}', desc: 'Stato validazione prestazione' },
  { code: '{avanzamento_percentuale}', desc: 'Percentuale completamento' },
  { code: '{stato_valutazione}', desc: 'Stato complessivo della scheda' },
  { code: '{link_piattaforma}', desc: 'Link di accesso alla piattaforma' }
]

// Mock data for live sample preview inside modal
const sampleVariables = computed(() => ({
  ente: branding.org_name,
  nome_referente: 'Dott. Mario Rossi, Dott.ssa Laura Bianchi',
  email_referente: 'referente.esempio@ente.example.it',
  telefono_referente: '000 1234567',
  qualifica_referente: 'Referenti Valutazione Partecipativa',
  dipartimento: 'Dipartimento Affari Generali e Risorse Umane',
  codice_struttura: 'AFFARI_GEN',
  email_struttura: 'affarigenerali@ente.example.it',
  anno_campagna: String(currentCalendarYear),
  titolo_campagna: `Valutazione Partecipativa ${currentCalendarYear}`,
  data_termine: `31/12/${currentCalendarYear}`,
  prestazione_scelta: 'Sportello telematico istanze e certificazioni',
  stato_prestazione: 'Confermata dal Coordinamento',
  avanzamento_percentuale: '40%',
  stato_valutazione: 'IN_CORSO',
  link_piattaforma: platformOrigin.value
}))

const sampleLiveSubject = computed(() => replaceVariables(templateForm.value.subject || '', sampleVariables.value))
const sampleLiveBody = computed(() => replaceVariables(templateForm.value.body || '', sampleVariables.value))

function replaceVariables(text, vars) {
  if (!text) return ''
  let res = text
  for (const [key, val] of Object.entries(vars)) {
    const regex = new RegExp(`\\{\\s*${key}\\s*\\}`, 'gi')
    const safeVal = val == null ? '' : String(val)
    res = res.replace(regex, () => safeVal)
  }
  return res
}

// Focused single referent (when ?user_id= is provided in URL)
const focusedReferent = computed(() => {
  if (!focusedUserId.value) return null
  for (const s of structures.value) {
    const found = (s.referents || []).find(r => r.id === focusedUserId.value)
    if (found) {
      return { structure: s, referent: found }
    }
  }
  return null
})

function clearFocusedReferent() {
  focusedUserId.value = null
  router.replace({ query: {} })
  selectedStructureIds.value = structures.value.map(s => s.department_id)
}

// Computeds for templates
const defaultTemplates = computed(() => templates.value.filter(t => t.is_default))
const customTemplates = computed(() => templates.value.filter(t => !t.is_default))

const selectedTemplate = computed(() => {
  return templates.value.find(t => t.id === selectedTemplateId.value) || templates.value[0] || null
})

const templateHasStructurePlaceholders = computed(() => {
  if (!selectedTemplate.value) return false
  const txt = `${selectedTemplate.value.subject || ''}\n${selectedTemplate.value.body || ''}`
  return /\{\s*(dipartimento|codice_struttura|email_struttura|nome_referente|email_referente|telefono_referente|qualifica_referente|prestazione_scelta|stato_prestazione|avanzamento_percentuale|stato_valutazione)\s*\}/i.test(txt)
})

// Computeds for structures
const filteredStructures = computed(() => {
  let list = structures.value
  if (focusedReferent.value) {
    list = list.filter(s => s.department_id === focusedReferent.value.structure.department_id)
  }
  if (!searchStructure.value || !searchStructure.value.trim()) {
    return list
  }
  const q = searchStructure.value.toLowerCase().trim()
  return list.filter(s => {
    const matchName = s.department_name?.toLowerCase().includes(q)
    const matchCode = s.department_code?.toLowerCase().includes(q)
    const matchService = s.service_name?.toLowerCase().includes(q)
    const matchRef = s.referents?.some(r => 
      r.full_name?.toLowerCase().includes(q) || r.email?.toLowerCase().includes(q)
    )
    return matchName || matchCode || matchService || matchRef
  })
})

const missingServiceStructuresCount = computed(() => {
  return structures.value.filter(s => !s.service_name || !s.service_name.trim()).length
})

const incompletePhasesStructuresCount = computed(() => {
  return structures.value.filter(s => s.progress_percentage < 100 && s.evaluation_status !== 'COMPLETATA' && s.evaluation_status !== 'TRASMESSO').length
})

const totalReferentsCount = computed(() => {
  return structures.value.reduce((acc, s) => acc + (s.referents_count || (s.department_email ? 1 : 0)), 0)
})

const selectedReferentsCount = computed(() => {
  if (focusedReferent.value) return 1
  const selectedSet = new Set(selectedStructureIds.value)
  return structures.value
    .filter(s => selectedSet.has(s.department_id))
    .reduce((acc, s) => acc + (s.referents_count || (s.department_email ? 1 : 0)), 0)
})

const selectedEmailsList = computed(() => {
  if (focusedReferent.value?.referent?.email) {
    return [focusedReferent.value.referent.email]
  }
  const selectedSet = new Set(selectedStructureIds.value)
  const emails = []
  for (const s of structures.value) {
    if (selectedSet.has(s.department_id)) {
      if (s.recipient_emails && s.recipient_emails.length > 0) {
        emails.push(...s.recipient_emails)
      } else if (s.department_email) {
        emails.push(s.department_email)
      }
    }
  }
  return Array.from(new Set(emails)).filter(Boolean)
})

const singleTargetMode = computed(() => {
  return Boolean(focusedReferent.value) || selectedStructureIds.value.length === 1
})

const cumulativePreview = computed(() => {
  if (!selectedTemplate.value) return { subject: '', body: '' }
  const t = selectedTemplate.value
  const c = activeCampaign.value
  const year = c ? c.year : currentCalendarYear
  const deadline = formatShortDate(c?.end_date) || `31/12/${year}`

  // If single referent focused or single structure selected, use REAL data!
  if (focusedReferent.value) {
    const vars = buildVariablesForStructure(focusedReferent.value.structure, focusedReferent.value.referent)
    return {
      subject: replaceVariables(t.subject, vars),
      body: replaceVariables(t.body, vars)
    }
  }

  if (selectedStructureIds.value.length === 1) {
    const singleStruct = structures.value.find(s => s.department_id === selectedStructureIds.value[0])
    if (singleStruct) {
      const vars = buildVariablesForStructure(singleStruct)
      return {
        subject: replaceVariables(t.subject, vars),
        body: replaceVariables(t.body, vars)
      }
    }
  }

  const collectiveVars = {
    ente: branding.org_name,
    dipartimento: `Strutture di ${branding.org_name}`,
    codice_struttura: 'Tutte le strutture selezionate',
    email_struttura: branding.org_email || 'coordinamento@ente.example.it',
    nome_referente: 'Referenti per la Valutazione Partecipativa',
    email_referente: 'vedi indirizzi in CCN',
    telefono_referente: 'Recapiti in anagrafica',
    qualifica_referente: 'Referenti delle Strutture',
    anno_campagna: String(year),
    titolo_campagna: c ? c.title : `Valutazione Partecipativa ${year}`,
    data_termine: deadline,
    prestazione_scelta: 'prestazione erogata indicata nella scheda della propria struttura',
    descrizione_prestazione: '',
    stato_prestazione: 'consultabile nella scheda dipartimentale',
    avanzamento_percentuale: 'consultabile in piattaforma',
    stato_valutazione: 'in corso di monitoraggio',
    link_piattaforma: platformOrigin.value
  }

  return {
    subject: replaceVariables(t.subject, collectiveVars),
    body: replaceVariables(t.body, collectiveVars)
  }
})

// Mailto link for selected target(s)
const cumulativeMailtoUrl = computed(() => {
  if (selectedEmailsList.value.length === 0 || !selectedTemplate.value) return '#'
  const { subject, body } = cumulativePreview.value

  if (focusedReferent.value?.referent?.email) {
    return `mailto:${focusedReferent.value.referent.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
  }

  if (selectedStructureIds.value.length === 1) {
    const to = selectedEmailsList.value.join(',')
    return `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
  }

  const bcc = selectedEmailsList.value.join(',')
  const coordTo = branding.org_email || ''
  return `mailto:${coordTo}?bcc=${encodeURIComponent(bcc)}&subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
})

const isAllSelected = computed(() => {
  return filteredStructures.value.length > 0 && filteredStructures.value.every(s => selectedStructureIds.value.includes(s.department_id))
})

const isMissingServiceSelected = computed(() => {
  const missing = structures.value.filter(s => !s.service_name || !s.service_name.trim())
  return missing.length > 0 && missing.every(s => selectedStructureIds.value.includes(s.department_id))
})

const isIncompleteSelected = computed(() => {
  const incomplete = structures.value.filter(s => s.progress_percentage < 100)
  return incomplete.length > 0 && incomplete.every(s => selectedStructureIds.value.includes(s.department_id))
})

// Lifecycle
onMounted(async () => {
  if (route.query.user_id) {
    const uid = parseInt(route.query.user_id, 10)
    if (!isNaN(uid)) focusedUserId.value = uid
  }
  await loadData()
})

watch(() => route.query.user_id, (newVal) => {
  if (newVal) {
    const uid = parseInt(newVal, 10)
    focusedUserId.value = isNaN(uid) ? null : uid
    if (focusedReferent.value) {
      selectedStructureIds.value = [focusedReferent.value.structure.department_id]
    }
  } else {
    focusedUserId.value = null
  }
})

async function loadData() {
  try {
    const [campRes, tmplRes, structRes] = await Promise.all([
      api.getActiveCampaign().catch(() => null),
      api.getCommunicationTemplates().catch(() => []),
      api.getStructuresContext().catch(() => [])
    ])

    activeCampaign.value = campRes
    templates.value = tmplRes
    structures.value = structRes

    if (templates.value.length > 0 && !selectedTemplateId.value) {
      selectedTemplateId.value = templates.value[0].id
    }

    if (focusedReferent.value) {
      selectedStructureIds.value = [focusedReferent.value.structure.department_id]
    } else if (route.query.department_id) {
      const deptId = parseInt(route.query.department_id, 10)
      selectedStructureIds.value = !isNaN(deptId) ? [deptId] : structures.value.map(s => s.department_id)
    } else {
      // Default select all structures
      selectedStructureIds.value = structures.value.map(s => s.department_id)
    }
  } catch (err) {
    console.error('Errore nel caricamento dei dati di comunicazione:', err)
  }
}

function onTemplateDropdownChange() {
  // Trigger re-render of precompiled previews
}

// Structure Checkbox toggles
function isStructureSelected(deptId) {
  return selectedStructureIds.value.includes(deptId)
}

function toggleStructureSelection(deptId) {
  const idx = selectedStructureIds.value.indexOf(deptId)
  if (idx !== -1) {
    selectedStructureIds.value.splice(idx, 1)
  } else {
    selectedStructureIds.value.push(deptId)
  }
}

function selectAllStructures() {
  selectedStructureIds.value = filteredStructures.value.map(s => s.department_id)
}

function deselectAllStructures() {
  selectedStructureIds.value = []
}

function selectMissingServiceStructures() {
  selectedStructureIds.value = structures.value
    .filter(s => !s.service_name || !s.service_name.trim())
    .map(s => s.department_id)
}

function selectIncompletePhasesStructures() {
  selectedStructureIds.value = structures.value
    .filter(s => s.progress_percentage < 100)
    .map(s => s.department_id)
}

// Precompilation helpers per structure (or single referent if specified)
function buildVariablesForStructure(s, singleReferent = null) {
  const c = activeCampaign.value
  const hasService = Boolean(s.service_name && s.service_name.trim())
  const serviceStatus = s.is_service_confirmed
    ? 'Confermata dal Coordinamento'
    : (hasService ? 'In attesa di validazione' : 'Da comunicare (Non ancora inserita)')

  let referentNames = ''
  let referentEmails = ''
  let referentPhones = ''
  let referentJobs = ''

  const targetRef = singleReferent || (focusedReferent.value && focusedReferent.value.structure.department_id === s.department_id ? focusedReferent.value.referent : null)

  if (targetRef) {
    referentNames = targetRef.full_name || ''
    referentEmails = targetRef.email || ''
    referentPhones = targetRef.phone || 'Non specificato'
    referentJobs = targetRef.job_title || 'Referente Dipartimentale'
  } else if (s.referents && s.referents.length > 0) {
    referentNames = s.referents.map(r => r.full_name).join(', ')
    referentEmails = s.referents.map(r => r.email).filter(Boolean).join(', ')
    referentPhones = s.referents.map(r => r.phone).filter(Boolean).join(', ') || 'Non specificato'
    referentJobs = s.referents.map(r => r.job_title).filter(Boolean).join(', ') || 'Referenti Dipartimentali'
  } else {
    referentNames = `Referenti per la Valutazione Partecipativa del ${s.department_name}`
    referentEmails = s.department_email || ''
    referentPhones = 'Ufficio'
    referentJobs = 'Struttura Organizzativa'
  }

  return {
    ente: branding.org_name,
    dipartimento: s.department_name || '',
    codice_struttura: s.department_code || '',
    email_struttura: s.department_email || 'Non specificata',
    nome_referente: referentNames,
    email_referente: referentEmails,
    telefono_referente: referentPhones,
    qualifica_referente: referentJobs,
    anno_campagna: String(c ? c.year : currentCalendarYear),
    titolo_campagna: c ? c.title : `Valutazione Partecipativa ${currentCalendarYear}`,
    data_termine: formatShortDate(c?.end_date) || `31/12/${currentCalendarYear}`,
    prestazione_scelta: hasService ? s.service_name.trim() : 'Non ancora comunicata',
    descrizione_prestazione: s.service_description || 'Non specificata',
    stato_prestazione: serviceStatus,
    avanzamento_percentuale: `${s.progress_percentage}%`,
    stato_valutazione: s.evaluation_status || 'NON_AVVIATA',
    link_piattaforma: platformOrigin.value
  }
}

function getPrecompiledSubjectForStructure(s) {
  if (!selectedTemplate.value) return ''
  const vars = buildVariablesForStructure(s)
  return replaceVariables(selectedTemplate.value.subject, vars)
}

function getPrecompiledBodyForStructure(s) {
  if (!selectedTemplate.value) return ''
  const vars = buildVariablesForStructure(s)
  return replaceVariables(selectedTemplate.value.body, vars)
}

function getMailtoForStructure(s) {
  if (!selectedTemplate.value) return '#'
  const subject = getPrecompiledSubjectForStructure(s)
  const body = getPrecompiledBodyForStructure(s)
  if (focusedReferent.value && focusedReferent.value.structure.department_id === s.department_id) {
    return `mailto:${focusedReferent.value.referent.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
  }
  const to = (s.recipient_emails && s.recipient_emails.length > 0)
    ? s.recipient_emails.join(',')
    : (s.department_email || '')
  return `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}

function getMailtoForReferent(s, refItem) {
  if (!selectedTemplate.value || !refItem?.email) return '#'
  const vars = buildVariablesForStructure(s, refItem)
  const subject = replaceVariables(selectedTemplate.value.subject, vars)
  const body = replaceVariables(selectedTemplate.value.body, vars)
  return `mailto:${refItem.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}

function copyStructureMessage(s) {
  const body = getPrecompiledBodyForStructure(s)
  copyText(body, `Testo per ${s.department_name} copiato negli appunti!`)
}

async function copySelectedEmails() {
  if (selectedEmailsList.value.length === 0) {
    showToast('Nessuna email da copiare')
    return
  }
  const text = selectedEmailsList.value.join(', ')
  await copyText(text, `${selectedEmailsList.value.length} indirizzi email copiati negli appunti!`)
}

// Copy Utilities
async function copyText(text, successMsg = 'Copiato negli appunti!') {
  try {
    await navigator.clipboard.writeText(text)
    showToast(successMsg)
  } catch (err) {
    showToast('Impossibile copiare automaticamente.')
  }
}

function showToast(msg) {
  toastMessage.value = msg
  setTimeout(() => {
    toastMessage.value = ''
  }, 3000)
}

// Template Management Modals
function openCreateTemplateModal() {
  editingTemplateId.value = null
  templateForm.value = {
    title: '',
    category: 'GENERALE',
    subject: '[Valutazione Partecipativa {anno_campagna}] ',
    body: (
      "Gentili {nome_referente},\n" +
      "in qualità di Referenti per il {dipartimento} ({codice_struttura}),\n\n" +
      "con la presente si comunica quanto segue nell'ambito del ciclo annuale {anno_campagna}...\n\n" +
      "Riepilogo stato attuale:\n" +
      "• Struttura: {dipartimento}\n" +
      "• Prestazione indicata: {prestazione_scelta}\n" +
      "• Termine ultimo: {data_termine}\n\n" +
      "Piattaforma istituzionale:\n{link_piattaforma}\n\n" +
      "Cordiali saluti,\n" +
      "Struttura di Coordinamento Valutazione Partecipativa\n" +
      "{ente}"
    )
  }
  isTemplateModalOpen.value = true
}

function openEditTemplateModal(tmpl) {
  editingTemplateId.value = tmpl.id
  templateForm.value = {
    title: tmpl.title,
    category: tmpl.category || 'GENERALE',
    subject: tmpl.subject,
    body: tmpl.body
  }
  isTemplateModalOpen.value = true
}

function useTemplateForDispatch(tmpl) {
  selectedTemplateId.value = tmpl.id
  activeTab.value = 'dispatch'
  showToast(`Modello "${tmpl.title}" selezionato per l'invio`)
}

function insertTag(tagCode) {
  const isSubject = lastFocusedField.value === 'subject'
  const el = isSubject ? subjectInputRef.value : bodyTextareaRef.value
  const fieldKey = isSubject ? 'subject' : 'body'
  if (!el) {
    templateForm.value[fieldKey] = (templateForm.value[fieldKey] || '') + tagCode
    return
  }

  const start = el.selectionStart || 0
  const end = el.selectionEnd || 0
  const current = templateForm.value[fieldKey] || ''
  templateForm.value[fieldKey] = current.substring(0, start) + tagCode + current.substring(end)

  setTimeout(() => {
    el.focus()
    el.selectionStart = el.selectionEnd = start + tagCode.length
  }, 0)
}

async function saveTemplate() {
  if (!templateForm.value.title.trim()) {
    alert('Inserisci il titolo del modello')
    return
  }
  if (!templateForm.value.subject.trim()) {
    alert("Inserisci l'oggetto dell'email")
    return
  }
  if (!templateForm.value.body.trim()) {
    alert('Inserisci il testo del messaggio')
    return
  }

  isSavingTemplate.value = true
  try {
    if (editingTemplateId.value) {
      const updated = await api.updateCommunicationTemplate(editingTemplateId.value, {
        title: templateForm.value.title.trim(),
        category: templateForm.value.category,
        subject: templateForm.value.subject.trim(),
        body: templateForm.value.body.trim()
      })
      const idx = templates.value.findIndex(t => t.id === editingTemplateId.value)
      if (idx !== -1) templates.value[idx] = updated
      selectedTemplateId.value = updated.id
      showToast('Modello aggiornato con successo')
    } else {
      const created = await api.createCommunicationTemplate({
        title: templateForm.value.title.trim(),
        category: templateForm.value.category,
        subject: templateForm.value.subject.trim(),
        body: templateForm.value.body.trim()
      })
      templates.value.push(created)
      selectedTemplateId.value = created.id
      activeTab.value = 'dispatch'
      showToast('Nuovo template creato e selezionato per l\'invio!')
    }
    isTemplateModalOpen.value = false
  } catch (err) {
    alert('Errore nel salvataggio del template: ' + (err.message || err))
  } finally {
    isSavingTemplate.value = false
  }
}

async function deleteTemplate(tmpl) {
  if (tmpl.is_default) {
    alert('I modelli istituzionali di sistema non possono essere eliminati.')
    return
  }
  if (!confirm(`Sei sicuro di voler eliminare il modello "${tmpl.title}"?`)) {
    return
  }

  try {
    await api.deleteCommunicationTemplate(tmpl.id)
    templates.value = templates.value.filter(t => t.id !== tmpl.id)
    if (selectedTemplateId.value === tmpl.id) {
      selectedTemplateId.value = templates.value[0]?.id || null
    }
    showToast(`Modello "${tmpl.title}" eliminato`)
  } catch (err) {
    alert('Errore nella cancellazione: ' + (err.message || err))
  }
}

// Helpers
function formatShortDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return dateStr
  return d.toLocaleDateString('it-IT')
}

function getCategoryLabel(cat) {
  const map = {
    FASE_1: 'Fase 1 - Prestazione Scelta',
    FASE_2: 'Fase 2 - Mapping Stakeholders',
    FASE_3: 'Fase 3 - Focus Group',
    FASE_4: 'Fase 4 - Miglioramenti',
    FASE_5: 'Fase 5 - Customer Satisfaction',
    SCADENZE: 'Scadenza & Termini',
    GENERALE: 'Comunicazione'
  }
  return map[cat] || cat || 'Generale'
}

function getCategoryBadgeClass(cat) {
  const map = {
    FASE_1: 'bg-amber-100 text-amber-900 border border-amber-300',
    FASE_2: 'bg-cyan-100 text-cyan-900 border border-cyan-300',
    FASE_3: 'bg-purple-100 text-purple-900 border border-purple-300',
    FASE_4: 'bg-teal-100 text-teal-900 border border-teal-300',
    FASE_5: 'bg-emerald-100 text-emerald-900 border border-emerald-300',
    SCADENZE: 'bg-rose-100 text-rose-900 border border-rose-300',
    GENERALE: 'bg-slate-100 text-slate-800 border border-slate-300'
  }
  return map[cat] || 'bg-slate-100 text-slate-800'
}
</script>

<style scoped>
@keyframes scaleUp {
  from {
    opacity: 0;
    transform: scale(0.96);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.animate-scale-up {
  animation: scaleUp 0.18s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.animate-fade-in {
  animation: fadeIn 0.2s ease-out forwards;
}
</style>
