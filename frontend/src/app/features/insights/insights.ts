import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { InsightStats, InsightsService } from '../../core/services/insights.service';

@Component({
  selector: 'app-insights',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './insights.html',
  styleUrl: './insights.scss',
})
export class InsightsPage implements OnInit {
  private readonly insightsService = inject(InsightsService);

  readonly stats = signal<InsightStats | null>(null);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  ngOnInit(): void {
    this.insightsService.getStats().subscribe({
      next: (data) => {
        this.stats.set(data);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load insights');
        this.isLoading.set(false);
      },
    });
  }

  getStatusEntries(): { key: string; value: number }[] {
    const breakdown = this.stats()?.status_breakdown ?? {};
    return Object.entries(breakdown).map(([key, value]) => ({ key, value }));
  }

  getSourceEntries(): { key: string; value: number }[] {
    const breakdown = this.stats()?.source_breakdown ?? {};
    return Object.entries(breakdown).map(([key, value]) => ({ key, value }));
  }

  formatLabel(value: string): string {
    return value.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase());
  }

  getBarWidth(value: number, max: number): string {
    return max > 0 ? `${Math.round((value / max) * 100)}%` : '0%';
  }

  getMaxStatusValue(): number {
    const vals = Object.values(this.stats()?.status_breakdown ?? {});
    return vals.length > 0 ? Math.max(...vals) : 1;
  }

  getMaxSourceValue(): number {
    const vals = Object.values(this.stats()?.source_breakdown ?? {});
    return vals.length > 0 ? Math.max(...vals) : 1;
  }
}
