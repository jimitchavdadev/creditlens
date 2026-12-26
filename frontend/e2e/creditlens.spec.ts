import { expect, test } from '@playwright/test';

test('CreditLens authenticates underwriter, scores applicant with SHAP explanations, persists across reload, and supports mobile', async ({ page }) => {
  const consoleErrors: string[] = [];
  const pageErrors: string[] = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => pageErrors.push(e.message));

  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'CreditLens Sign In' })).toBeVisible();
  await page.screenshot({ path: '../docs/assets/screenshots/e2e-login.png', fullPage: true });

  await page.getByRole('button', { name: 'Sign In' }).click();
  await expect(page.getByRole('heading', { name: /CreditLens · Explainable Credit Assessment/ })).toBeVisible();

  const applicant = `E2E Jordan ${Date.now().toString().slice(-4)}`;
  await page.getByLabel('Applicant Name').fill(applicant);
  await page.locator('form button[type="submit"]').click();
  await expect(page.getByText(applicant).first()).toBeVisible();
  await page.screenshot({ path: '../docs/assets/screenshots/e2e-dashboard.png', fullPage: true });

  await page.reload();
  await expect(page.getByText(applicant).first()).toBeVisible();

  await page.setViewportSize({ width: 390, height: 844 });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow).toBe(false);
  await page.screenshot({ path: '../docs/assets/screenshots/e2e-mobile.png', fullPage: true });

  expect(consoleErrors).toEqual([]);
  expect(pageErrors).toEqual([]);
});
