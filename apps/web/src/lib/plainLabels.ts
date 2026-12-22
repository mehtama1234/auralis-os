const FUNDAMENTAL_LIMIT_LABELS: Record<string, string> = {
  information: 'Missing Info',
  waiting_or_movement: 'Data Movement',
  feedback_or_delay: 'Late Feedback',
  sample_support: 'Few Examples',
  boundary_constraint: 'Hard Fences',
  incentive_or_proxy_gap: 'Scorecard Gap',
};

const SCOPE_LABELS: Record<string, string> = {
  complete_source_read: 'Full source read',
  selected_sections_read: 'Selected sections read',
  unavailable: 'Source unavailable',
};

export function formatLimitLabel(raw: string): string {
  const key = raw.trim().toLowerCase();
  if (key in FUNDAMENTAL_LIMIT_LABELS) {
    return FUNDAMENTAL_LIMIT_LABELS[key];
  }
  return raw
    .split(/[_\s]+/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

export function formatScopeLabel(raw: string): string {
  const key = raw.trim().toLowerCase();
  if (key in SCOPE_LABELS) {
    return SCOPE_LABELS[key];
  }
  return raw.replace(/_/g, ' ');
}
