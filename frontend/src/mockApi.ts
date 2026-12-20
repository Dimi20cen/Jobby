import type {
  Application,
  ApplicationRequest,
  CvSource,
  CvSourceCreateRequest,
  CvSourceRequest,
  CvSourceSummary,
} from './types'

let nextApplicationId = 4

const mockApplications: Application[] = [
  {
    id: '00000000-0000-4000-8000-000000000001',
    company: 'Hartmann Packaging A/S',
    role: 'AI Engineer',
    status: 'applied',
    location: 'Kongens Lyngby, Denmark',
    job_description: 'Build internal AI workflows for production planning and document automation.',
    notes: 'Good fit. Mention practical production systems and EU work authorization.',
    url: 'https://example.com/hartmann-ai-engineer',
    created_at: '2026-06-10T09:00:00Z',
    updated_at: '2026-06-13T12:30:00Z',
  },
  {
    id: '00000000-0000-4000-8000-000000000002',
    company: 'Wuerth Elektronik Group',
    role: 'Applied AI Engineer',
    status: 'interviewing',
    location: 'Munich, Germany',
    job_description: 'Applied ML and automation for engineering support workflows.',
    notes: 'Prepare examples around RAG, monitoring, and human review loops.',
    url: 'https://example.com/wuerth-applied-ai',
    created_at: '2026-06-12T08:15:00Z',
    updated_at: '2026-06-18T16:45:00Z',
  },
  {
    id: '00000000-0000-4000-8000-000000000003',
    company: 'Northstar Labs',
    role: 'Backend AI Product Engineer',
    status: 'rejected',
    location: 'Remote',
    job_description: null,
    notes: 'Rejected after screen. Nice team, not enough product analytics emphasis.',
    url: '',
    created_at: '2026-05-29T11:20:00Z',
    updated_at: '2026-06-03T10:00:00Z',
  },
]

const mockCvSources: CvSource[] = [
  {
    slug: 'ai_engineer',
    markdown_content: `---
role: AI Engineer
---

## Experience

### Example AI Automation Platform

- Built FastAPI services for AI-assisted document workflows.

## Skills

- Python
- **Backend:** FastAPI, PostgreSQL
`,
  },
  {
    slug: 'software_engineer',
    markdown_content: `---
role: Software Engineer
---

## Experience

### Product Engineering

- Built full-stack features with Vue, TypeScript, and Python.
`,
  },
  {
    slug: 'data_engineer',
    markdown_content: `---
role: Data Engineer
---

## Experience

### Analytics Pipeline

- Built reliable SQL and Python data pipelines.
`,
  },
  {
    slug: 'ml_engineer',
    markdown_content: `---
role: ML Engineer
---

## Experience

### Model Evaluation

- Evaluated and shipped machine learning workflows.
`,
  },
  {
    slug: 'devops_engineer',
    markdown_content: `---
role: DevOps Engineer
---

## Experience

### Deployment Automation

- Automated Linux deployments and CI/CD workflows.
`,
  },
]

const mockCvSourceUpdatedAtBySlug: Record<string, string> = {
  ai_engineer: '2026-06-25T12:00:00Z',
  software_engineer: '2026-06-24T12:00:00Z',
  data_engineer: '2026-06-23T12:00:00Z',
  ml_engineer: '2026-06-22T12:00:00Z',
  devops_engineer: '2026-06-21T12:00:00Z',
}

function createTimestamp() {
  return new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
}

function cloneApplication(application: Application) {
  return { ...application }
}

function readRoleFromMarkdown(markdownContent: string) {
  const roleMatch = markdownContent.match(/^role:\s*(.+)$/m)
  return roleMatch?.[1]?.trim() || 'CV'
}

function createCvSourceSummary(cvSource: CvSource): CvSourceSummary {
  return {
    slug: cvSource.slug,
    role: readRoleFromMarkdown(cvSource.markdown_content),
    filename: `${cvSource.slug.replaceAll('_', '-')}.pdf`,
    updated_at: mockCvSourceUpdatedAtBySlug[cvSource.slug] ?? createTimestamp(),
  }
}

function cloneCvSource(cvSource: CvSource) {
  return { ...cvSource }
}

export async function listMockApplications() {
  return [...mockApplications]
    .sort((firstApplication, secondApplication) =>
      secondApplication.updated_at.localeCompare(firstApplication.updated_at),
    )
    .map(cloneApplication)
}

export async function getMockApplication(applicationId: string) {
  const application = mockApplications.find(
    (currentApplication) => currentApplication.id === applicationId,
  )

  if (!application) {
    throw new Error('Application not found')
  }

  return cloneApplication(application)
}

export async function createMockApplication(applicationRequest: ApplicationRequest) {
  const timestamp = createTimestamp()
  const application: Application = {
    id: `00000000-0000-4000-8000-${String(nextApplicationId).padStart(12, '0')}`,
    ...applicationRequest,
    created_at: timestamp,
    updated_at: timestamp,
  }

  nextApplicationId += 1
  mockApplications.unshift(application)

  return cloneApplication(application)
}

export async function updateMockApplication(
  applicationId: string,
  applicationRequest: ApplicationRequest,
) {
  const applicationIndex = mockApplications.findIndex(
    (currentApplication) => currentApplication.id === applicationId,
  )

  if (applicationIndex === -1) {
    throw new Error('Application not found')
  }

  const updatedApplication: Application = {
    id: applicationId,
    ...applicationRequest,
    created_at: mockApplications[applicationIndex].created_at,
    updated_at: createTimestamp(),
  }

  mockApplications[applicationIndex] = updatedApplication

  return cloneApplication(updatedApplication)
}

export async function deleteMockApplication(applicationId: string) {
  const applicationIndex = mockApplications.findIndex(
    (currentApplication) => currentApplication.id === applicationId,
  )

  if (applicationIndex === -1) {
    throw new Error('Application not found')
  }

  mockApplications.splice(applicationIndex, 1)
}

export async function listMockCvSources() {
  return mockCvSources
    .map(createCvSourceSummary)
    .sort((firstCvSource, secondCvSource) =>
      secondCvSource.updated_at.localeCompare(firstCvSource.updated_at),
    )
}

export async function getMockCvSource(slug: string) {
  const cvSource = mockCvSources.find((currentCvSource) => currentCvSource.slug === slug)
  if (!cvSource) {
    throw new Error('CV source not found')
  }

  return cloneCvSource(cvSource)
}

export async function createMockCvSource(cvSourceCreateRequest: CvSourceCreateRequest) {
  if (mockCvSources.some((cvSource) => cvSource.slug === cvSourceCreateRequest.slug)) {
    throw new Error('CV source already exists')
  }

  const cvSource: CvSource = {
    slug: cvSourceCreateRequest.slug,
    markdown_content: cvSourceCreateRequest.markdown_content,
  }
  mockCvSources.push(cvSource)
  mockCvSourceUpdatedAtBySlug[cvSource.slug] = createTimestamp()
  return cloneCvSource(cvSource)
}

export async function updateMockCvSource(slug: string, cvSourceRequest: CvSourceRequest) {
  const cvSource = mockCvSources.find((currentCvSource) => currentCvSource.slug === slug)
  if (!cvSource) {
    throw new Error('CV source not found')
  }

  cvSource.markdown_content = cvSourceRequest.markdown_content
  mockCvSourceUpdatedAtBySlug[slug] = createTimestamp()
  return cloneCvSource(cvSource)
}

export async function deleteMockCvSource(slug: string) {
  const cvSourceIndex = mockCvSources.findIndex((cvSource) => cvSource.slug === slug)
  if (cvSourceIndex === -1) {
    throw new Error('CV source not found')
  }

  mockCvSources.splice(cvSourceIndex, 1)
  delete mockCvSourceUpdatedAtBySlug[slug]
}

export function getMockCvSourceDownloadUrl(slug: string) {
  return `data:application/pdf,Mock%20PDF%20for%20${encodeURIComponent(slug)}`
}
