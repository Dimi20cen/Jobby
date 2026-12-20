import {
  createApplication,
  createCvSource,
  deleteApplication,
  deleteCvSource,
  getApplication,
  getCvSource,
  getCvSourceDownloadUrl,
  listApplications,
  listCvSources,
  updateApplication,
  updateCvSource,
} from './api'
import {
  createMockApplication,
  createMockCvSource,
  deleteMockApplication,
  deleteMockCvSource,
  getMockApplication,
  getMockCvSource,
  getMockCvSourceDownloadUrl,
  listMockApplications,
  listMockCvSources,
  updateMockApplication,
  updateMockCvSource,
} from './mockApi'

const useMockApplications = import.meta.env.VITE_USE_MOCKS === 'true'

export const applicationService = {
  listApplications: useMockApplications ? listMockApplications : listApplications,
  getApplication: useMockApplications ? getMockApplication : getApplication,
  createApplication: useMockApplications ? createMockApplication : createApplication,
  updateApplication: useMockApplications ? updateMockApplication : updateApplication,
  deleteApplication: useMockApplications ? deleteMockApplication : deleteApplication,
  listCvSources: useMockApplications ? listMockCvSources : listCvSources,
  getCvSource: useMockApplications ? getMockCvSource : getCvSource,
  createCvSource: useMockApplications ? createMockCvSource : createCvSource,
  updateCvSource: useMockApplications ? updateMockCvSource : updateCvSource,
  deleteCvSource: useMockApplications ? deleteMockCvSource : deleteCvSource,
  getCvSourceDownloadUrl: useMockApplications ? getMockCvSourceDownloadUrl : getCvSourceDownloadUrl,
}
