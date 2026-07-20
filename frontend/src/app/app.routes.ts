import { Routes } from '@angular/router';

import { AppShell } from './core/layout/app-shell';
import { ApplicationsPage } from './features/applications/applications';
import { InsightsPage } from './features/insights/insights';
import { KanbanPage } from './features/kanban/kanban';
import { ResumesPage } from './features/resumes/resumes';
import { ActivityPage } from './features/activity/activity';
import { LoginPage } from './features/auth/login/login';
import { RegisterPage } from './features/auth/register/register';
import { DashboardPage } from './features/dashboard/dashboard';
import { ProfilePage } from './features/profile/profile';
import { SettingsPage } from './features/settings/settings';
import { authGuard, guestGuard } from './core/auth/auth.guard';

export const routes: Routes = [
  {
    path: 'login',
    component: LoginPage,
    canActivate: [guestGuard],
    title: 'Login · Jobseeker',
  },
  {
    path: 'register',
    component: RegisterPage,
    canActivate: [guestGuard],
    title: 'Register · Jobseeker',
  },
  {
    path: '',
    component: AppShell,
    canActivate: [authGuard],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'dashboard' },
      { path: 'dashboard', component: DashboardPage, title: 'Dashboard · Jobseeker' },
      { path: 'pipeline', component: KanbanPage, title: 'Pipeline · Jobseeker' },
      { path: 'applications', component: ApplicationsPage, title: 'Applications · Jobseeker' },
      { path: 'applications/:id/activity', component: ActivityPage, title: 'Activity · Jobseeker' },
      { path: 'analytics', component: InsightsPage, title: 'Analytics · Jobseeker' },
      { path: 'resumes', component: ResumesPage, title: 'Resumes · Jobseeker' },
      { path: 'profile', component: ProfilePage, title: 'Profile · Jobseeker' },
      { path: 'settings', component: SettingsPage, title: 'Settings · Jobseeker' },
    ],
  },
  { path: '**', redirectTo: 'dashboard' },
];
