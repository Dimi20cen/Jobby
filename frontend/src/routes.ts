import type { RouteRecordRaw } from 'vue-router'

import CvSources from './views/CvSources.vue'
import Detail from './views/Detail.vue'
import Overview from './views/Overview.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/jobby',
    component: Overview,
  },
  {
    path: '/jobby/new',
    component: Detail,
  },
  {
    path: '/jobby/cvs',
    component: CvSources,
  },
  {
    path: '/jobby/:id',
    component: Detail,
  },
]

export default routes
