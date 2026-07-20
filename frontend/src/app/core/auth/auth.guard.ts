import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';
import { AuthService } from './auth.service';

export const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isAuthenticated) {
    // Check if user has completed onboarding
    const hasCompletedOnboarding = localStorage.getItem('ascendra_onboarding_completed');
    if (!hasCompletedOnboarding) {
      router.navigate(['/onboarding']);
      return false;
    }
    return true;
  }

  return authService.refresh().pipe(
    map(() => {
      // Check onboarding after refresh
      const hasCompletedOnboarding = localStorage.getItem('ascendra_onboarding_completed');
      if (!hasCompletedOnboarding) {
        router.navigate(['/onboarding']);
        return false;
      }
      return true;
    }),
    catchError(() => {
      router.navigate(['/login']);
      return of(false);
    })
  );
};

export const guestGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isAuthenticated) {
    const hasCompletedOnboarding = localStorage.getItem('ascendra_onboarding_completed');
    if (!hasCompletedOnboarding) {
      router.navigate(['/onboarding']);
    } else {
      router.navigate(['/dashboard']);
    }
    return false;
  }

  return authService.refresh().pipe(
    map(() => {
      const hasCompletedOnboarding = localStorage.getItem('ascendra_onboarding_completed');
      if (!hasCompletedOnboarding) {
        router.navigate(['/onboarding']);
      } else {
        router.navigate(['/dashboard']);
      }
      return false;
    }),
    catchError(() => {
      return of(true);
    })
  );
};
