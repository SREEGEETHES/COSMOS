import { test, expect } from '@playwright/test';

test('Render Cosmic Scene and capture screenshot', async ({ page }) => {
  // Mock device width for mobile view
  await page.setViewportSize({ width: 390, height: 844 });
  
  // Go to local frontend
  await page.goto('http://localhost:5173/');

  // Wait for portal to render
  await page.waitForTimeout(2000);
  
  // Try looking for Tamil text first or English text, Vite might take a sec
  await page.waitForSelector('text="ஜோதிட பிரபஞ்சம்"', { timeout: 10000 }).catch(() => {});
  await page.waitForSelector('text="Jyotish Cosmos"', { timeout: 10000 }).catch(() => {});
  
  // Fill in birth details
  await page.fill('input[placeholder="பெயர்"]', 'Sreegeethesh');
  // Trigger language to english to make selectors easier
  await page.click('button[aria-label="English Language"]');
  
  await page.screenshot({ path: 'tests/screenshots/v2/portal.png' });

  // Fill in birth details
  await page.fill('input[placeholder="Name"]', 'Sreegeethesh');
  await page.selectOption('select[aria-label="Gender"]', 'male');
  
  // Need to select a place to enable the button
  await page.fill('input[aria-label="Birth Place"]', 'Thiruthani');
  await page.waitForSelector('li:has-text("Thiruthani, IN")');
  await page.click('li:has-text("Thiruthani, IN")');

  // Let's just click default button (generate)
  await page.click('button:has-text("Enter Cosmos")');

  // Wait for Cosmic Scene
  await page.waitForTimeout(5000); // Wait for scene to load
  await page.screenshot({ path: 'tests/screenshots/v2/cosmic_scene.png' });
  
  // Tap on a planet (e.g., Sun) to trigger the card (we can try to click center or a known element)
  await page.mouse.click(195, 422); // Click center
  await page.waitForTimeout(1000);
  await page.screenshot({ path: 'tests/screenshots/v2/cosmic_scene_card.png' });

});
