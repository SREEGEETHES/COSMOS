# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: tests/e2e/test_visual_v2.spec.ts >> Render Cosmic Scene and capture screenshot
- Location: tests/e2e/test_visual_v2.spec.ts:3:1

# Error details

```
TimeoutError: page.waitForSelector: Timeout 10000ms exceeded.
Call log:
  - waiting for locator('text=Jyotish Cosmos') to be visible

```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - generic [ref=e4]:
    - heading "ஜோதிட பிரபஞ்சம்" [level=1] [ref=e5]
    - generic [ref=e6]:
      - button "Tamil Language" [ref=e7] [cursor=pointer]: தமிழ்
      - button "English Language" [ref=e8] [cursor=pointer]: English
    - generic [ref=e9]:
      - textbox "Name" [ref=e10]:
        - /placeholder: பெயர்
      - combobox "Gender" [ref=e11]:
        - option "ஆண்" [selected]
        - option "பெண்"
        - option "மற்றவை"
      - textbox "Birth Date" [ref=e12]: 2000-01-01
      - textbox "Birth Time" [ref=e13]: 12:00
      - textbox "Birth Place" [ref=e15]:
        - /placeholder: பிறந்த இடம்
      - button "Enter Cosmos" [ref=e16] [cursor=pointer]: பிரபஞ்சத்தில் நுழைய
  - button "Enter XR" [ref=e24] [cursor=pointer]
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('Render Cosmic Scene and capture screenshot', async ({ page }) => {
  4  |   // Mock device width for mobile view
  5  |   await page.setViewportSize({ width: 390, height: 844 });
  6  |   
  7  |   // Go to local frontend
  8  |   await page.goto('http://localhost:5173/');
  9  | 
  10 |   // Wait for portal to render
> 11 |   await page.waitForSelector('text=Jyotish Cosmos', { timeout: 10000 });
     |              ^ TimeoutError: page.waitForSelector: Timeout 10000ms exceeded.
  12 |   await page.screenshot({ path: 'tests/screenshots/v2/portal.png' });
  13 | 
  14 |   // Fill in birth details
  15 |   await page.fill('input[placeholder="பெயர்"]', 'Sreegeethesh');
  16 |   await page.selectOption('select:has-option("Male")', 'Male'); // Ensure exact match logic or index logic
  17 |   // Just trigger generate directly if possible, or fill mandatory
  18 |   
  19 |   // Let's just click default button (generate)
  20 |   await page.click('button:has-text("ஜாதகத்தை உருவாக்கு")');
  21 | 
  22 |   // Wait for Cosmic Scene
  23 |   await page.waitForTimeout(5000); // Wait for scene to load
  24 |   await page.screenshot({ path: 'tests/screenshots/v2/cosmic_scene.png' });
  25 |   
  26 |   // Tap on a planet (e.g., Sun) to trigger the card (we can try to click center or a known element)
  27 |   await page.mouse.click(195, 422); // Click center
  28 |   await page.waitForTimeout(1000);
  29 |   await page.screenshot({ path: 'tests/screenshots/v2/cosmic_scene_card.png' });
  30 | 
  31 | });
  32 | 
```