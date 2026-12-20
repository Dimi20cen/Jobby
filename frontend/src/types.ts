import type { components } from './generated/jobby-api'

type JobbySchemas = components['schemas']

export type Application = JobbySchemas['ApplicationResponse']
export type ApplicationRequest = JobbySchemas['ApplicationRequest']
export type ApplicationStatus = Application['status']

export const applicationStatuses = [
  'applied',
  'interviewing',
  'offered',
  'rejected',
] as const satisfies readonly ApplicationStatus[]



export type CvSourceSummary = JobbySchemas['CvSourceSummaryResponse']
export type CvSource = JobbySchemas['CvSourceResponse']
export type CvSourceRequest = JobbySchemas['CvSourceRequest']
export type CvSourceCreateRequest = JobbySchemas['CvSourceCreateRequest']
