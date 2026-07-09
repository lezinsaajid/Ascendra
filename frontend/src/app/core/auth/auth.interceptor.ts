import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, switchMap, throwError } from 'rxjs';
import { AuthService } from './auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  let authReq = req;
  const token = authService.accessToken;

  if (token) {
    authReq = req.clone({
      headers: req.headers.set('Authorization', `Bearer ${token}`),
    });
  }

  return next(authReq).pipe(
    catchError((error) => {
      if (error instanceof HttpErrorResponse && error.status === 401) {
        // If refresh endpoint failed, clear auth and redirect to login
        if (req.url.endsWith('/auth/refresh')) {
          authService.clearAuth();
          router.navigate(['/login']);
          return throwError(() => error);
        }

        // Attempt token rotation using cookie-based refresh
        return authService.refresh().pipe(
          switchMap((res) => {
            const retryReq = req.clone({
              headers: req.headers.set('Authorization', `Bearer ${res.access_token}`),
            });
            return next(retryReq);
          }),
          catchError((refreshError) => {
            authService.clearAuth();
            router.navigate(['/login']);
            return throwError(() => refreshError);
          })
        );
      }

      return throwError(() => error);
    })
  );
};
