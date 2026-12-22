import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
  testDir: './e2e_tests',
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
