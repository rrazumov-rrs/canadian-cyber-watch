/**
 * Shared UTC date formatting for public records.
 * Date-only values and ISO timestamps are displayed in UTC to avoid
 * changing a source date based on the reader's local timezone.
 */
export function formatDate(value: string | null | undefined): string {
  if (!value) return "Date not supplied";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.valueOf())) return "Date not supplied";
  return parsed.toLocaleDateString("en-CA", {
    timeZone: "UTC",
    dateStyle: "medium",
  });
}

export function formatDateTimeUtc(value: string | null | undefined): string {
  if (!value) return "Date not supplied";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.valueOf())) return "Date not supplied";
  return parsed.toLocaleString("en-CA", { timeZone: "UTC" }) + " UTC";
}
