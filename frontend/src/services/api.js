const API_BASE = '/api'

async function request(endpoint, options = {}) {
  const token = localStorage.getItem('val_part_token')
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    ...(options.headers || {})
  }

  // Handle FormData or non-json if ever needed
  if (options.body instanceof FormData) {
    delete headers['Content-Type']
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers
  })

  if (response.status === 401) {
    localStorage.removeItem('val_part_token')
    localStorage.removeItem('val_part_user')
    if (window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    throw new Error('Sessione scaduta o non autorizzata. Effettua nuovamente il login.')
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    const errorMsg = errorData.detail || `Errore del server: ${response.status}`
    throw new Error(errorMsg)
  }

  // Handle blob/download if Content-Disposition exists
  const disposition = response.headers.get('Content-Disposition')
  if (disposition && disposition.includes('attachment')) {
    return response.blob()
  }

  return response.json()
}

export const api = {
  // Auth & Users
  login: (email, password) => request('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password })
  }),
  getMe: () => request('/auth/me'),
  getUsers: (params = {}) => {
    const q = new URLSearchParams()
    if (params.department_id) q.append('department_id', params.department_id)
    if (params.search) q.append('search', params.search)
    if (params.role) q.append('role', params.role)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/auth/users${qs}`)
  },
  createUser: (data) => request('/auth/users', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateUser: (id, data) => request(`/auth/users/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  deleteUser: (id) => request(`/auth/users/${id}`, {
    method: 'DELETE'
  }),

  // Departments
  getDepartments: () => request('/departments'),
  getDepartment: (id) => request(`/departments/${id}`),
  createDepartment: (data, campaignId = null) => {
    const qs = campaignId ? `?campaign_id=${campaignId}` : ''
    return request(`/departments${qs}`, {
      method: 'POST',
      body: JSON.stringify(data)
    })
  },
  updateDepartment: (id, data) => request(`/departments/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  downloadDepartmentsCsvTemplate: async () => {
    const token = localStorage.getItem('val_part_token')
    const response = await fetch(`${API_BASE}/departments/csv-template`, {
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      }
    })
    if (!response.ok) throw new Error('Errore nel download del template CSV')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `template_strutture.csv`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    a.remove()
  },
  importDepartmentsCsv: (file, campaignId = null) => {
    const formData = new FormData()
    formData.append('file', file)
    if (campaignId) {
      formData.append('campaign_id', String(campaignId))
    }
    const qs = campaignId ? `?campaign_id=${campaignId}` : ''
    return request(`/departments/import-csv${qs}`, {
      method: 'POST',
      body: formData
    })
  },

  // Evaluations
  getEvaluations: (campaignId = null, status = null) => {
    const params = new URLSearchParams()
    if (campaignId) params.append('campaign_id', campaignId)
    if (status) params.append('status_filter', status)
    const qs = params.toString() ? `?${params.toString()}` : ''
    return request(`/evaluations${qs}`)
  },
  getEvaluationDetail: (id) => request(`/evaluations/${id}`),
  updateServiceName: (id, serviceName, serviceDescription = '') => request(`/evaluations/${id}/service-name`, {
    method: 'PUT',
    body: JSON.stringify({ service_name: serviceName, service_description: serviceDescription })
  }),
  confirmService: (id, serviceName = '', serviceDescription = '') => request(`/evaluations/${id}/confirm-service`, {
    method: 'POST',
    body: JSON.stringify({ service_name: serviceName, service_description: serviceDescription })
  }),
  unlockService: (id) => request(`/evaluations/${id}/unlock-service`, {
    method: 'POST'
  }),
  updatePhase: (id, phaseNumber, content, status) => request(`/evaluations/${id}/phases/${phaseNumber}`, {
    method: 'PUT',
    body: JSON.stringify({ content, status })
  }),
  generateFinalReport: (id) => request(`/evaluations/${id}/generate-final-report`, {
    method: 'POST'
  }),
  updateFinalReport: (id, finalReport) => request(`/evaluations/${id}/final-report`, {
    method: 'PUT',
    body: JSON.stringify({ final_report: finalReport })
  }),
  submitEvaluation: (id) => request(`/evaluations/${id}/submit`, {
    method: 'POST'
  }),
  reopenEvaluation: (id, reason = '') => request(`/evaluations/${id}/reopen`, {
    method: 'POST',
    body: JSON.stringify({ reason })
  }),
  downloadEvaluationPdf: async (id, deptCode = 'DIP', year = '') => {
    const token = localStorage.getItem('val_part_token')
    const response = await fetch(`${API_BASE}/evaluations/${id}/pdf`, {
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      }
    })
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || 'Errore nella generazione del PDF')
    }
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    const yStr = year || new Date().getFullYear()
    a.download = `Relazione_Finale_Valutazione_Partecipativa_${deptCode}_${yStr}.pdf`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    a.remove()
  },

  // Attachments
  getPhaseAttachments: (evaluationId, phaseNumber) => request(`/evaluations/${evaluationId}/phases/${phaseNumber}/attachments`),
  uploadPhaseAttachment: async (evaluationId, phaseNumber, file) => {
    const token = localStorage.getItem('val_part_token')
    const formData = new FormData()
    formData.append('file', file)
    const response = await fetch(`${API_BASE}/evaluations/${evaluationId}/phases/${phaseNumber}/attachments`, {
      method: 'POST',
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      },
      body: formData
    })
    if (!response.ok) {
      const err = await response.json().catch(() => ({}))
      throw new Error(err.detail || 'Errore nel caricamento del file')
    }
    return response.json()
  },
  downloadAttachment: async (evaluationId, attachmentId, originalFilename = 'documento') => {
    const token = localStorage.getItem('val_part_token')
    const response = await fetch(`${API_BASE}/evaluations/${evaluationId}/attachments/${attachmentId}/download`, {
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      }
    })
    if (!response.ok) {
      const err = await response.json().catch(() => ({}))
      throw new Error(err.detail || 'Errore durante il download dell\'allegato')
    }
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = originalFilename
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    a.remove()
  },
  deleteAttachment: (evaluationId, attachmentId) => request(`/evaluations/${evaluationId}/attachments/${attachmentId}`, {
    method: 'DELETE'
  }),

  // Notes
  getNotes: (evaluationId) => request(`/evaluations/${evaluationId}/notes`),
  addNote: (evaluationId, content, phaseNumber = null) => request(`/evaluations/${evaluationId}/notes`, {
    method: 'POST',
    body: JSON.stringify({ content, phase_number: phaseNumber })
  }),
  resolveNote: (noteId, isResolved) => request(`/evaluations/notes/${noteId}/resolve`, {
    method: 'PUT',
    body: JSON.stringify({ is_resolved: isResolved })
  }),

  // Activity
  getActivities: (limit = 50, departmentId = null) => {
    const params = new URLSearchParams({ limit: limit.toString() })
    if (departmentId) params.append('department_id', departmentId)
    return request(`/activity?${params.toString()}`)
  },

  // Export
  getSummary: (campaignId = null) => {
    const qs = campaignId ? `?campaign_id=${campaignId}` : ''
    return request(`/export/summary${qs}`)
  },
  downloadCsv: async (campaignId = null) => {
    const qs = campaignId ? `?campaign_id=${campaignId}` : ''
    const token = localStorage.getItem('val_part_token')
    const response = await fetch(`${API_BASE}/export/csv${qs}`, {
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      }
    })
    if (!response.ok) throw new Error('Errore nel download del file CSV')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `monitoraggio_valutazione_partecipativa_${new Date().toISOString().slice(0, 10)}.csv`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    a.remove()
  },

  // Support Tickets
  getTickets: (params = {}) => {
    const q = new URLSearchParams()
    if (params.status) q.append('status_filter', params.status)
    if (params.category) q.append('category_filter', params.category)
    if (params.department_id) q.append('department_id', params.department_id)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/support/tickets${qs}`)
  },
  getTicketDetail: (id) => request(`/support/tickets/${id}`),
  createTicket: (data) => request('/support/tickets', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateTicket: (id, data) => request(`/support/tickets/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  deleteTicket: (id) => request(`/support/tickets/${id}`, {
    method: 'DELETE'
  }),

  // Platform Bug Reports (separate from department helpdesk)
  getBugReports: (params = {}) => {
    const q = new URLSearchParams()
    if (params.status) q.append('status_filter', params.status)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/support/bugs${qs}`)
  },
  createBugReport: (data) => request('/support/bugs', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateBugReport: (id, data) => request(`/support/bugs/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  deleteBugReport: (id) => request(`/support/bugs/${id}`, {
    method: 'DELETE'
  }),

  // Campaigns & Annual Cicli Control
  getCampaigns: () => request('/campaigns'),
  getActiveCampaign: () => request('/campaigns/active'),
  createCampaign: (data) => request('/campaigns', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateCampaign: (id, data) => request(`/campaigns/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  activateCampaign: (id) => request(`/campaigns/${id}/activate`, {
    method: 'POST'
  }),
  deactivateCampaign: (id) => request(`/campaigns/${id}/deactivate`, {
    method: 'POST'
  }),
  suspendCampaign: (id) => request(`/campaigns/${id}/suspend`, {
    method: 'POST'
  }),
  resumeCampaign: (id) => request(`/campaigns/${id}/resume`, {
    method: 'POST'
  }),
  deleteCampaign: (id) => request(`/campaigns/${id}`, {
    method: 'DELETE'
  }),
  updateCampaignGuidelines: (campaignId, notesGuidelines) => request(`/campaigns/${campaignId}/guidelines`, {
    method: 'PUT',
    body: JSON.stringify({ notes_guidelines: notesGuidelines })
  }),
  getCampaignAuditLogs: () => request('/campaigns/audit-logs'),

  // Campaign Departments Management
  getCampaignDepartments: (campaignId) => request(`/campaigns/${campaignId}/departments`),
  copyDepartmentsFromPrevious: (campaignId) => request(`/campaigns/${campaignId}/copy-from-previous`, {
    method: 'POST'
  }),
  addDepartmentToCampaign: (campaignId, departmentId) => request(`/campaigns/${campaignId}/departments`, {
    method: 'POST',
    body: JSON.stringify({ department_id: departmentId })
  }),
  removeDepartmentFromCampaign: (campaignId, departmentId) => request(`/campaigns/${campaignId}/departments/${departmentId}`, {
    method: 'DELETE'
  }),

  // Communications & Precompiled Templates
  getCommunicationTemplates: () => request('/communications/templates'),
  getCommunicationTemplate: (id) => request(`/communications/templates/${id}`),
  createCommunicationTemplate: (data) => request('/communications/templates', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateCommunicationTemplate: (id, data) => request(`/communications/templates/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  deleteCommunicationTemplate: (id) => request(`/communications/templates/${id}`, {
    method: 'DELETE'
  }),
  getReferentsContext: (params = {}) => {
    const q = new URLSearchParams()
    if (params.campaign_id) q.append('campaign_id', params.campaign_id)
    if (params.department_id) q.append('department_id', params.department_id)
    if (params.search) q.append('search', params.search)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/communications/referents-context${qs}`)
  },
  getStructuresContext: (params = {}) => {
    const q = new URLSearchParams()
    if (params.campaign_id) q.append('campaign_id', params.campaign_id)
    if (params.search) q.append('search', params.search)
    if (params.condition_filter) q.append('condition_filter', params.condition_filter)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/communications/structures-context${qs}`)
  },
  previewCommunication: (data) => request('/communications/preview', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  getPrecompiledBatch: (params = {}) => {
    const q = new URLSearchParams()
    if (params.template_id) q.append('template_id', params.template_id)
    if (params.campaign_id) q.append('campaign_id', params.campaign_id)
    if (params.department_id) q.append('department_id', params.department_id)
    if (params.user_id) q.append('user_id', params.user_id)
    if (params.filter_condition) q.append('filter_condition', params.filter_condition)
    const qs = q.toString() ? `?${q.toString()}` : ''
    return request(`/communications/precompiled-batch${qs}`)
  }
}

