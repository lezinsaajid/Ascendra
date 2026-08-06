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
import { OnboardingPage } from './features/onboarding/onboarding';
import { ApplicationDetailsPage } from './features/application-details/application-details';
import { QuickAddPage } from './features/quick-add/quick-add';
import { authGuard, guestGuard } from './core/auth/auth.guard';

export const routes: Routes = [
  {
    path: 'login',
    component: LoginPage,
    canActivate: [guestGuard],
    title: 'Login · Ascendra',
  },
  {
    path: 'register',
    component: RegisterPage,
    canActivate: [guestGuard],
    title: 'Register · Ascendra',
  },
  {
    path: '',
    component: AppShell,
    canActivate: [authGuard],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'dashboard' },
      { path: 'onboarding', component: OnboardingPage, title: 'Onboarding · Ascendra' },
      { path: 'dashboard', component: DashboardPage, title: 'Dashboard · Ascendra' },
      { path: 'pipeline', component: KanbanPage, title: 'Pipeline · Ascendra' },
      { path: 'applications', component: ApplicationsPage, title: 'Applications · Ascendra' },
      { path: 'applications/quick-add', component: QuickAddPage, title: 'Quick Add · Ascendra' },
      { path: 'applications/:id', component: ApplicationDetailsPage, title: 'Application Details · Ascendra' },
      { path: 'applications/:id/activity', component: ActivityPage, title: 'Activity · Ascendra' },
      { path: 'analytics', component: InsightsPage, title: 'Analytics · Ascendra' },
      { path: 'resumes', component: ResumesPage, title: 'Resumes · Ascendra' },
      { path: 'profile', component: ProfilePage, title: 'Profile · Ascendra' },
      { path: 'settings', component: SettingsPage, title: 'Settings · Ascendra' },
    ],
  },
  { path: '**', redirectTo: 'dashboard' },
];
