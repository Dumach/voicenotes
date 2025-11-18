import { createWebHistory, createRouter } from 'vue-router'

const routes = [
	{ path: "/", name: "home", component: () => import("./pages/HomePage.vue") },
	{ path: "/transcription", name: "transcription", component: () => import("./pages/TranscriptionPage.vue") },
	{ path: "/audio", name: "audio", component: () => import("./pages/AudioPage.vue") },
]

export const router = createRouter({
	history: createWebHistory(),
	routes
})