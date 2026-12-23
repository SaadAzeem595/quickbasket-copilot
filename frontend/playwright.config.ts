import { defineConfig } from '@playwright/test'
const live = process.env.QB_TEST_URL
export default defineConfig({
  testDir:'tests', workers:1, reporter:'list',
  use:{baseURL:live || 'http://127.0.0.1:5173',channel:'chrome',viewport:{width:1440,height:920}},
  webServer:live ? undefined : {command:'npm run dev -- --strictPort',url:'http://127.0.0.1:5173'},
})
