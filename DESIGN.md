# Jobby — Design

- [Jobby — Design](#jobby--design)
  - [Stack](#stack)
  - [Direction](#direction)
  - [Color Palette](#color-palette)
  - [Typography](#typography)
  - [Spacing](#spacing)
  - [Navigation](#navigation)
  - [Layout](#layout)
    - [Overview Layout](#overview-layout)
    - [Detail](#detail)
    - [CVs](#cvs)
  - [Components (initial)](#components-initial)

## Stack

- **Framework:** Vue 3 + Vite, TypeScript
- **Styling:** Tailwind CSS
- **Routing:** Vue Router
- **Icons:** Lucide

## Direction

A calm, minimal tool. Low visual noise.

## Color Palette

| Token        | Hex       | Use                                          |
|--------------|-----------|-----------------------------------------------|
| `bg`         | `#F7F8F0` | App background                                |
| `surface`    | `#FFFFFF` | Cards, table, panels                          |
| `border`     | `#E2E5DC` | Dividers, table borders (light tint of bg)    |
| `text`       | `#355872` | Primary text, company names (clickable)       |
| `text-dim`   | `#7A8A99` | Secondary text — labels, "Updated X ago"      |
| `accent`     | `#7AAACE` | Buttons, links, focus rings                   |
| `accent-soft`| `#9CD5FF` | Status pill background, hover states          |

## Typography

- **Body / UI**: `Inter`
- **Monospace**: `JetBrains Mono` — dates, URLs

Scale (three sizes):
- `text-sm` (13px) — table labels (COMPANY, ROLE...), timestamps
- `text-base` (15px) — body text, table cell content
- `text-lg` (20px) — view titles, company name on detail view

## Spacing

Tailwind defaults. Convention:
- `gap-2` — between related items (label + value, icon + text)
- `gap-4` — between fields within a section
- `gap-8` — between distinct sections

## Navigation

Three views, navigated like normal pages:

- **Overview is the default/home view** for Jobby (`/jobby`)
- **CVs** is a separate source-editing view (`/jobby/cvs`)
- Clicking a **company name** (or anywhere on the row except the edit/delete
  icons) navigates to that application's **Detail view** (`/jobby/:id`)
- Detail view has a **back link** (e.g. "← Applications") at the top, returning
  to Overview with filters/sort preserved
- Edit (pencil) and delete (trash) icons in the table act directly on that row
  *without* navigating — edit opens the Detail view in an editable state (or
  inline edit, TBD during build); delete shows a confirm and removes the row
  in place

## Layout

### Overview Layout

Two cards.

**First card — activity heatmap.** A GitHub-style contribution grid showing
the last 30 days of application activity (cells arranged in columns of weeks ×
rows of weekdays). Each cell = one day; its shade reflects how many
applications were created that day.

- **Data source:** computed client-side from the already-fetched applications
  list, grouping by `created_at` date. No dedicated backend endpoint — at
  personal scale (tens–hundreds of applications) sending all rows to the
  browser is cheap. If the dataset ever grows large enough that this is
  wasteful, the upgrade path is a `GET /applications/daily-counts` backend
  endpoint; deliberately deferred until then.
- **Color (stepped, on-palette):** discrete intensity buckets rather than a
  continuous gradient, for glanceable distinction:
  - 0 applications → `border` (quiet, but cell still visible)
  - 1–2 → `accent-soft`
  - 3–4 → `accent`
  - 5+ → `text` (darkest)
- **Layout:** 30 days, most recent day at the end. Hovering a cell shows the
  date and count (tooltip).

**Second card — the applications table,** full width. Column header row
includes a location filter dropdown (`All ▾`) on the right.

```
┌───────────────────────────────────────────────────────────────┐
│ COMPANY                 ROLE          LOCATION   [All ▾]    + │
├───────────────────────────────────────────────────────────────┤
│ Hartmann Packaging A/S   AI Engineer   Kongens   ⦿Applied  ✎ 🗑│
│ Updated Jun 13, 2026     Lyngby, Denmark                      │
├───────────────────────────────────────────────────────────────┤
│ Würth Elektronik Group   Applied AI... Munich    ⦿Applied  ✎ 🗑│
│ Updated Jun 13, 2026                                          │
└───────────────────────────────────────────────────────────────┘
```

Each row:
- **Company name** — bold, `text` color (`#355872`), acts as the link to Detail
- **"Updated X"** — `text-dim`, small, below company name
- **Role** — regular weight, `text` color
- **Location** — regular weight, may wrap to two lines
- **Status pill** — `accent-soft` background, `text` color text, rounded full
- **Edit / Delete icons** — `accent` for edit, a muted red for delete, right-aligned

A "+" button sits right to the status pill, opening a blank
Detail view in create mode.




### Detail

Two columns. Back link at top, company + role + applied date as the page title
(all editable), status as a dropdown near the title — all spanning the full
width above the columns.

**Left column** — editable application fields (location, job description,
notes, URL), followed by Save and Delete buttons.

**Right column** — emails related to this application, in two groups:
- **Needs review** (top) — suggested email threads with a match score, not
  yet confirmed. Each has a way to confirm ("Link") or dismiss ("Not this one")
- **Linked** (below) — emails already confirmed as related to this application

```
┌──────────────────────────────────────────────────────────┐
│ ← Applications                                            │
│                                                            │
│ Hartmann Packaging A/S                                    │
│ AI Engineer                              [Applied ▾]      │
│ Applied <date>                                            │
├─────────────────────────────┬────────────────────────────┤
│ Location: ...                │ NEEDS REVIEW               │
│ Job description: ...          │ ┌────────────────────────┐│
│                                │ │ "Re: your application.."││
│ Notes: ...                     │ │ 82% match  [Link][✕]    ││
│ URL: ...                       │ └────────────────────────┘│
│                                │                            │
│ [Save]  [Delete]               │ LINKED                     │
│                                │ ┌────────────────────────┐│
│                                │ │ "Interview invitation"  ││
│                                │ │ Jun 10, 2026             ││
│                                │ └────────────────────────┘│
└─────────────────────────────┴────────────────────────────┘
```

If there are no suggested or linked emails at all, the right column shows an
empty state inviting the user to connect/sync Gmail.

### CVs

The CVs view edits Markdown CV source files and downloads generated PDFs. CVs
are file-backed sources, not application-specific documents.

Top area:
- Jobby subnav (`Applications`, `CVs`) sits above the page title.
- Page title is just `CVs`.
- No explanatory subtitle.

Main panel:
- Header row contains CV source tabs and creation control.
- Show the three most recently edited CV sources as visible tabs.
- Additional CV sources go into a `More` dropdown.
- The icon-only New CV button sits beside the `More` dropdown.
- Remove decorative overflow icons; the dropdown is enough.

Editor layout:
- Left side is the Markdown editor.
- Right side is a compact metadata/action panel.
- Metadata shows role, slug, generated PDF filename, and formatted updated time.
- Actions (`Download`, `Save`, `Delete`) live below the metadata.
- Save is visually active only when there are unsaved changes.
- Switching sources or deleting while dirty asks before discarding edits.

Editor direction:
- Current implementation uses a textarea.
- Preferred next upgrade is a CodeMirror 6 Markdown editor with line numbers,
  Markdown highlighting, soft wrap, and Cmd/Ctrl+S save.
- PDF preview is deferred; when added, it should use the backend renderer so it
  matches generated PDFs.

## Components (initial)

- `ActivityHeatmap` — 30-day GitHub-style grid, counts derived client-side
- `ApplicationTable` — the overview table (rows, header, location filter)
- `StatusPill` — rounded pill, single style for now, takes a `status` prop for
  future extensibility
- `FieldGroup` — label + input/textarea pairing for the detail form
- `JobbyNav` — in-app switch between Applications and CVs
- `CvSources` — CV source tabs, Markdown editor, metadata/actions panel
- `BackLink` — "← Applications" navigation element for Detail view
- `EmailSuggestionCard` — "needs review" email with match score + Link/Dismiss
  (placeholder until Gmail integration exists)
- `LinkedEmailCard` — confirmed email, simple display (placeholder)
- `EmailsPanel` — right column container; groups suggestions + linked emails,
  shows empty state when neither exists
