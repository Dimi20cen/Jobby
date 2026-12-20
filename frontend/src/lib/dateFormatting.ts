const compactDateFormatter = new Intl.DateTimeFormat('en', {
  month: 'short',
  day: 'numeric',
  year: 'numeric',
})

const compactDateTimeFormatter = new Intl.DateTimeFormat('en', {
  month: 'short',
  day: 'numeric',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

export function formatCompactDate(timestamp: string | null) {
  if (!timestamp) {
    return 'Not set'
  }

  return compactDateFormatter.format(new Date(timestamp))
}

export function formatUpdatedDate(timestamp: string) {
  return `Updated ${formatCompactDate(timestamp)}`
}

export function formatCompactDateTime(timestamp: string | null) {
  if (!timestamp) {
    return 'Not set'
  }

  return compactDateTimeFormatter.format(new Date(timestamp))
}

export function formatAppliedDate(timestamp: string | null) {
  return timestamp ? `Applied ${formatCompactDate(timestamp)}` : 'New application'
}
