import { test, expect } from '@playwright/test'

test.describe('User can search and manage cart', () => {
  test('Search for hammer and add to cart', async ({ page }) => {
    await page.goto('https://practicesoftwaretesting.com')
    await page.getByPlaceholder('Search').fill('hammer')
    await page.getByRole('button', { name: /Search/i }).click()
    await page.getByRole('link', { name: /Hammer A B C D E $12\.58/i }).click()
    // TODO: locator unavailable from initial page scrape — element appears after navigation
    await page.getByRole('button', { name: /Add to Cart/i }).click()
    expect(await page.getByRole('button', { name: /Cart/i })).toBeVisible()
    // TODO: locator unavailable from initial page scrape — element appears after navigation
  })

  test('Search with no results', async ({ page }) => {
    await page.goto('https://practicesoftwaretesting.com')
    await page.getByPlaceholder('Search').fill('nonexistenttool')
    await page.getByRole('button', { name: /Search/i }).click()
    // TODO: locator unavailable from initial page scrape — element appears after navigation
    expect(await page.getByText('No results found')).toBeVisible()
  })

  test('Add out of stock item to cart', async ({ page }) => {
    await page.goto('https://practicesoftwaretesting.com')
    await page.getByPlaceholder('Search').fill('Long Nose Pliers')
    await page.getByRole('button', { name: /Search/i }).click()
    await page.getByRole('link', { name: /Long Nose Pliers A B C D E Out of stock/i }).click()
    // TODO: locator unavailable from initial page scrape — element appears after navigation
    await page.getByRole('button', { name: /Add to Cart/i }).click()
    expect(await page.getByText('Item is out of stock')).toBeVisible()
    // TODO: locator unavailable from initial page scrape — element appears after navigation
  })
})