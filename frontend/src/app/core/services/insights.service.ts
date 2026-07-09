import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface InsightStats {
  total: number;
  active: number;
  offers: number;
  rejections: number;
  wishlist: number;
  this_week: number;
  response_rate: number;
  companies_count: number;
  status_breakdown: Record<string, number>;
  source_breakdown: Record<string, number>;
}

@Injectable({ providedIn: 'root' })
export class InsightsService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = `${environment.apiUrl}/insights`;

  getStats(): Observable<InsightStats> {
    return this.http.get<InsightStats>(`${this.apiUrl}/stats`);
  }
}
