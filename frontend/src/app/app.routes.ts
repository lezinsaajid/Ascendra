import { Routes } from '@angular/router';

import { AppShell } from './core/layout/app-shell';
import { ApplicationsPage } from './features/applications/applications';
import { InsightsPage } from './features/insights/insights';
import { KanbanPage } from './features/kanban/kanban';
import { ResumesPage } from './features/resumes/resumes';

export const routes: Routes = [
  {
    path: '',
    component: AppShell,
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'kanban' },
      { path: 'kanban', component: KanbanPage, title: 'Kanban · Jobseeker' },
      { path: 'applications', component: ApplicationsPage, title: 'Applications · Jobseeker' },
      { path: 'insights', component: InsightsPage, title: 'Insights · Jobseeker' },
      { path: 'resumes', component: ResumesPage, title: 'Resumes · Jobseeker' },
    ],
  },
  { path: '**', redirectTo: 'kanban' },
];
