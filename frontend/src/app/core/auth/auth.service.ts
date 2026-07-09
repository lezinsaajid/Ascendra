import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, catchError, map, of, throwError } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

@Injectable({
  providedIn: 'root',
})
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = `${environment.apiUrl}/auth`;

  // In-memory access token management
  private token: string | null = null;

  // Signal-based user state
  readonly currentUser = signal<User | null>(null);

  // Flags to prevent infinite refresh loops
  private isRefreshing = false;
  private refreshAttempted = false;

  get accessToken(): string | null {
    return this.token;
  }

  set accessToken(value: string | null) {
    this.token = value;
  }

  get isAuthenticated(): boolean {
    return this.token !== null && this.currentUser() !== null;
  }

  register(payload: { email: string; password: string; full_name?: string }): Observable<User> {
    return this.http.post<User>(`${this.apiUrl}/register`, payload);
  }

  login(payload: { email: string; password: string }): Observable<TokenResponse> {
    return this.http.post<TokenResponse>(`${this.apiUrl}/login`, payload, { withCredentials: true }).pipe(
      map((res) => {
        this.token = res.access_token;
        this.currentUser.set(res.user);
        this.resetRefreshAttempted(); // Reset flag on successful login
        return res;
      })
    );
  }

  refresh(): Observable<TokenResponse> {
    // Prevent concurrent refresh attempts
    if (this.isRefreshing) {
      return throwError(() => new Error('Refresh already in progress'));
    }

    this.isRefreshing = true;
    this.refreshAttempted = true;

    return this.http.post<TokenResponse>(`${this.apiUrl}/refresh`, {}, { withCredentials: true }).pipe(
      map((res) => {
        this.token = res.access_token;
        this.currentUser.set(res.user);
        this.isRefreshing = false;
        this.refreshAttempted = false;
        return res;
      }),
      catchError((err) => {
        this.clearAuth();
        this.isRefreshing = false;
        return throwError(() => err);
      })
    );
  }

  hasRefreshAttempted(): boolean {
    return this.refreshAttempted;
  }

  resetRefreshAttempted(): void {
    this.refreshAttempted = false;
  }

  logout(): Observable<void> {
    return this.http.post<void>(`${this.apiUrl}/logout`, {}, { withCredentials: true }).pipe(
      map(() => {
        this.clearAuth();
      }),
      catchError((err) => {
        this.clearAuth();
        return of(void 0);
      })
    );
  }

  clearAuth(): void {
    this.token = null;
    this.currentUser.set(null);
  }
}
