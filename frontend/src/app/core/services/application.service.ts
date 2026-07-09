import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface TagResponse { tag: string; }

export interface ApplicationResponse {
  id: string;
  user_id: string;
  company: string;
  title: string;
  status: string;
  priority: string;
  source: string;
  url: string | null;
  salary_range: string | null;
  notes: string | null;
  resume_id: string | null;
  applied_at: string | null;
  created_at: string;
  updated_at: string;
  tags: TagResponse[];
}

export interface ApplicationListResponse {
  items: ApplicationResponse[];
  total: number;
  skip: number;
  limit: number;
}

export interface ActivityLogResponse {
  id: string;
  application_id: string | null;
  activity_type: string;
  description: string;
  event_metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface ApplicationFilters {
  search?: string;
  status?: string;
  priority?: string;
  source?: string;
  tag?: string;
  skip?: number;
  limit?: number;
}

export interface ApplicationCreate {
  company: string;
  title: string;
  status?: string;
  priority?: string;
  source?: string;
  url?: string;
  salary_range?: string;
  notes?: string;
  resume_id?: string;
  applied_at?: string;
  tags?: string[];
}

export interface ApplicationUpdate {
  company?: string;
  title?: string;
  status?: string;
  priority?: string;
  source?: string;
  url?: string;
  salary_range?: string;
  notes?: string;
  resume_id?: string;
  applied_at?: string;
  tags?: string[];
}

@Injectable({ providedIn: 'root' })
export class ApplicationService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = `${environment.apiUrl}/applications`;

  listApplications(filters: ApplicationFilters = {}): Observable<ApplicationListResponse> {
    let params = new HttpParams();
    if (filters.search) params = params.set('search', filters.search);
    if (filters.status) params = params.set('status', filters.status);
    if (filters.priority) params = params.set('priority', filters.priority);
    if (filters.source) params = params.set('source', filters.source);
    if (filters.tag) params = params.set('tag', filters.tag);
    if (filters.skip !== undefined) params = params.set('skip', filters.skip);
    if (filters.limit !== undefined) params = params.set('limit', filters.limit);
    return this.http.get<ApplicationListResponse>(this.apiUrl, { params });
  }

  getApplication(id: string): Observable<ApplicationResponse> {
    return this.http.get<ApplicationResponse>(`${this.apiUrl}/${id}`);
  }

  createApplication(payload: ApplicationCreate): Observable<ApplicationResponse> {
    return this.http.post<ApplicationResponse>(this.apiUrl, payload);
  }

  updateApplication(id: string, payload: ApplicationUpdate): Observable<ApplicationResponse> {
    return this.http.patch<ApplicationResponse>(`${this.apiUrl}/${id}`, payload);
  }

  deleteApplication(id: string): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${id}`);
  }

  getActivity(id: string): Observable<ActivityLogResponse[]> {
    return this.http.get<ActivityLogResponse[]>(`${this.apiUrl}/${id}/activity`);
  }
}
