import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { loadBranding } from './stores/branding'
import './style.css'

loadBranding()

const app = createApp(App)
app.use(router)
app.mount('#app')
