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

  // Access token management with localStorage persistence
  private token: string | null = null;
  private readonly TOKEN_KEY = 'ascendra_access_token';
  private readonly USER_KEY = 'ascendra_user';

  // Signal-based user state
  readonly currentUser = signal<User | null>(null);

  // Flags to prevent infinite refresh loops
  private isRefreshing = false;
  private refreshAttempted = false;

  get accessToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem(this.TOKEN_KEY);
    }
    return this.token;
  }

  set accessToken(value: string | null) {
    this.token = value;
    if (value) {
      localStorage.setItem(this.TOKEN_KEY, value);
    } else {
      localStorage.removeItem(this.TOKEN_KEY);
    }
  }

  get isAuthenticated(): boolean {
    return this.accessToken !== null && this.currentUser() !== null;
  }

  register(payload: { email: string; password: string; full_name?: string }): Observable<User> {
    return this.http.post<User>(`${this.apiUrl}/register`, payload);
  }

  login(payload: { email: string; password: string }): Observable<TokenResponse> {
    return this.http.post<TokenResponse>(`${this.apiUrl}/login`, payload, { withCredentials: true }).pipe(
      map((res) => {
        this.token = res.access_token;
        this.currentUser.set(res.user);
        localStorage.setItem(this.TOKEN_KEY, res.access_token);
        localStorage.setItem(this.USER_KEY, JSON.stringify(res.user));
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
        localStorage.setItem(this.TOKEN_KEY, res.access_token);
        localStorage.setItem(this.USER_KEY, JSON.stringify(res.user));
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
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.USER_KEY);
  }

  initializeAuth(): void {
    const storedToken = localStorage.getItem(this.TOKEN_KEY);
    const storedUser = localStorage.getItem(this.USER_KEY);

    if (storedToken) {
      this.token = storedToken;
    }

    if (storedUser) {
      try {
        this.currentUser.set(JSON.parse(storedUser));
      } catch (e) {
        console.error('Failed to parse stored user data', e);
        localStorage.removeItem(this.USER_KEY);
      }
    }
  }
}
