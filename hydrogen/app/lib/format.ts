/** Indian-grouped rupees: 3500000 -> ₹35,00,000 (no paise on murtis). */
export function formatInr(amount: string | number) {
  const n = typeof amount === 'string' ? parseFloat(amount) : amount;
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);
}

/**
 * Unpriced pieces are stored at 0.00 in Shopify (the client has not supplied
 * prices yet). Treat 0 as "no price", never as free.
 */
export function isPriced(amount?: string | number | null) {
  if (amount == null) return false;
  const n = typeof amount === 'string' ? parseFloat(amount) : amount;
  return Number.isFinite(n) && n > 0;
}
