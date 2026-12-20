import type {
  Application,
  ApplicationRequest,
  CvSource,
  CvSourceCreateRequest,
  CvSourceRequest,
  CvSourceSummary,
} from './types'

interface ListApplicationsOptions {
  status?: string
  url?: string
  sort?: 'created_at' | 'updated_at'
  order?: 'asc' | 'desc'
}

const defaultJobbyApiBaseUrl = 'http://localhost:8002'
const jobbyApiBaseUrl = import.meta.env.VITE_JOBBY_API_BASE_URL ?? defaultJobbyApiBaseUrl

async function requestJson<ResponseBody>(
  path: string,
  requestInit: RequestInit = {},
): Promise<ResponseBody> {
  const response = await fetch(`${jobbyApiBaseUrl}${path}`, {
    ...requestInit,
    headers: {
      'Content-Type': 'application/json',
      ...requestInit.headers,
    },
  })

  if (!response.ok) {
    const errorResponseBody = await response.json().catch(() => null)
    const errorMessage =
      errorResponseBody && typeof errorResponseBody.detail === 'string'
        ? errorResponseBody.detail
        : `Request failed with ${response.status}`

    throw new Error(errorMessage)
  }

  if (response.status === 204) {
    return undefined as ResponseBody
  }

  return response.json() as Promise<ResponseBody>
}

export async function listApplications(options: ListApplicationsOptions = {}) {
  const searchParams = new URLSearchParams()

  if (options.status) {
    searchParams.set('status', options.status)
  }

  if (options.url) {
    searchParams.set('url', options.url)
  }

  searchParams.set('sort', options.sort ?? 'updated_at')
  searchParams.set('order', options.order ?? 'desc')

  return requestJson<Application[]>(`/applications?${searchParams.toString()}`)
}

export async function getApplication(applicationId: string) {
  return requestJson<Application>(`/applications/${applicationId}`)
}

export async function createApplication(applicationRequest: ApplicationRequest) {
  return requestJson<Application>('/applications', {
    method: 'POST',
    body: JSON.stringify(applicationRequest),
  })
}

export async function updateApplication(applicationId: string, applicationRequest: ApplicationRequest) {
  return requestJson<Application>(`/applications/${applicationId}`, {
    method: 'PUT',
    body: JSON.stringify(applicationRequest),
  })
}

export async function deleteApplication(applicationId: string) {
  return requestJson<void>(`/applications/${applicationId}`, {
    method: 'DELETE',
  })
}

export async function listCvSources() {
  return requestJson<CvSourceSummary[]>('/cv-sources')
}

export async function getCvSource(slug: string) {
  return requestJson<CvSource>(`/cv-sources/${encodeURIComponent(slug)}`)
}

export async function createCvSource(cvSourceCreateRequest: CvSourceCreateRequest) {
  return requestJson<CvSource>('/cv-sources', {
    method: 'POST',
    body: JSON.stringify(cvSourceCreateRequest),
  })
}

export async function updateCvSource(slug: string, cvSourceRequest: CvSourceRequest) {
  return requestJson<CvSource>(`/cv-sources/${encodeURIComponent(slug)}`, {
    method: 'PUT',
    body: JSON.stringify(cvSourceRequest),
  })
}

export async function deleteCvSource(slug: string) {
  return requestJson<void>(`/cv-sources/${encodeURIComponent(slug)}`, {
    method: 'DELETE',
  })
}

export function getCvSourceDownloadUrl(slug: string) {
  return `${jobbyApiBaseUrl}/cv-sources/${encodeURIComponent(slug)}/download.pdf`
}
