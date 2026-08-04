import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';
import { AuthService } from './auth.service';

export const authGuard: CanActivateFn = (route) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  console.log('[authGuard] Checking route:', route.routeConfig?.path, 'isAuthenticated:', authService.isAuthenticated);

  if (authService.isAuthenticated) {
    console.log('[authGuard] Authenticated, allowing access');
    return true;
  }

  console.log('[authGuard] Not authenticated, attempting refresh');
  return authService.refresh().pipe(
    map(() => {
      console.log('[authGuard] Refresh succeeded, allowing access');
      return true;
    }),
    catchError(() => {
      console.log('[authGuard] Refresh failed, redirecting to login');
      router.navigate(['/login']);
      return of(false);
    })
  );
};

export const guestGuard: CanActivateFn = (route) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  console.log('[guestGuard] Checking route:', route.routeConfig?.path, 'isAuthenticated:', authService.isAuthenticated);

  if (authService.isAuthenticated) {
    console.log('[guestGuard] Authenticated, redirecting to pipeline');
    router.navigate(['/pipeline']);
    return false;
  }

  console.log('[guestGuard] Not authenticated, allowing access');
  return true;
};
