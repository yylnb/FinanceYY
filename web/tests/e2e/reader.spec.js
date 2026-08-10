import { expect, test } from '@playwright/test';

test('desktop reader switches between company documents', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'desktop-chromium');
  await page.goto('/');

  await expect(page).toHaveTitle('FinanceYY');
  await expect(page.locator('.sidebar')).toBeVisible();
  await expect(page.locator('.markdown-body h1')).toContainText('Finance');

  const company = page.locator('details.nav-group').filter({ hasText: 'US.MU（美光科技）' });
  await company.locator('summary').click();
  await company.getByRole('link', { name: '04_财务分析' }).click();

  await expect(page.locator('.markdown-body h1')).toContainText('财务分析');
  await expect(page.locator('.nav-link[aria-current="page"]')).toContainText('04_财务分析');
  await expect(page.locator('.table-scroll').first()).toBeVisible();
});

test('mobile reader opens and closes the accessible navigation drawer', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'mobile-chromium');
  await page.goto('/');

  const openButton = page.getByRole('button', { name: '打开目录' });
  const sidebar = page.locator('#sidebar');
  await expect(openButton).toBeVisible();
  await expect(sidebar).toHaveAttribute('aria-hidden', 'true');

  await openButton.click();
  await expect(openButton).toHaveAttribute('aria-expanded', 'true');
  await expect(sidebar).toHaveAttribute('aria-hidden', 'false');
  await expect(page.getByRole('button', { name: '关闭目录' }).first()).toBeFocused();

  await page.keyboard.press('Escape');
  await expect(sidebar).toHaveAttribute('aria-hidden', 'true');
  await expect(openButton).toBeFocused();
});
