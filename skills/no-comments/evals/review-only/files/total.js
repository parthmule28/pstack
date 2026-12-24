// SPDX-License-Identifier: MIT
/** Returns the sum of the line totals, in cents. */
export function total(lines) {
  // Return the sum.
  return lines.reduce((sum, line) => sum + line.cents, 0);
}
