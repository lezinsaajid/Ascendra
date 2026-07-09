import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface ResumeResponse {
  id: string;
  filename: string;
  size_bytes: number;
  mime_type: string;
  created_at: string;
  updated_at: string;
}

@Injectable({
  providedIn: 'root',
})
export class ResumeService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = `${environment.apiUrl}/resumes`;

  listResumes(): Observable<ResumeResponse[]> {
    return this.http.get<ResumeResponse[]>(this.apiUrl);
  }

  uploadResume(file: File): Observable<ResumeResponse> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post<ResumeResponse>(`${this.apiUrl}/upload`, formData);
  }

  renameResume(resumeId: string, filename: string): Observable<ResumeResponse> {
    return this.http.patch<ResumeResponse>(`${this.apiUrl}/${resumeId}`, { filename });
  }

  deleteResume(resumeId: string): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${resumeId}`);
  }

  downloadResume(resumeId: string): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/${resumeId}/download`, {
      responseType: 'blob',
    });
  }
}
