import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { InsightStats, InsightsService } from '../../core/services/insights.service';

interface Recommendation {
  type: 'success' | 'warning' | 'info';
  title: string;
  description: string;
}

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
  readonly hasData = computed(() => !!this.stats() && (this.stats()!.total > 0 || this.stats()!.this_week > 0 || this.stats()!.offers > 0 || this.stats()!.rejections > 0));

  // Computed recommendations based on stats
  readonly recommendations = computed(() => {
    const data = this.stats();
    if (!data) return [];

    const recs: Recommendation[] = [];

    // Response rate analysis
    if (data.response_rate > 20) {
      recs.push({
        type: 'success',
        title: 'Strong Response Rate',
        description: `Your ${data.response_rate}% response rate is above average. Keep up the great work!`,
      });
    } else if (data.response_rate > 10) {
      recs.push({
        type: 'info',
        title: 'Moderate Response Rate',
        description: `Your ${data.response_rate}% response rate is decent. Consider refining your resume for target roles.`,
      });
    } else {
      recs.push({
        type: 'warning',
        title: 'Low Response Rate',
        description: `Your ${data.response_rate}% response rate needs improvement. Focus on quality over quantity.`,
      });
    }

    // Activity analysis
    if (data.this_week < 5) {
      recs.push({
        type: 'warning',
        title: 'Increase Application Activity',
        description: `You've only applied to ${data.this_week} roles this week. Aim for 5-10 quality applications.`,
      });
    }

    // Offer analysis
    if (data.offers > 0) {
      recs.push({
        type: 'success',
        title: 'Great Progress!',
        description: `You have ${data.offers} offer(s)! Review and negotiate terms that align with your goals.`,
      });
    }

    // Source analysis (TODO: Enhance when backend provides more detailed data)
    const sourceEntries = Object.entries(data.source_breakdown);
    if (sourceEntries.length > 0) {
      const topSource = sourceEntries.sort((a, b) => b[1] - a[1])[0];
      recs.push({
        type: 'info',
        title: 'Top Performing Source',
        description: `${this.formatLabel(topSource[0])} is your best channel with ${topSource[1]} applications. Focus your efforts here.`,
      });
    }

    return recs;
  });

  ngOnInit(): void {
    this.insightsService.getStats().subscribe({
      next: (data) => {
        this.stats.set({
          ...data,
          status_breakdown: data.status_breakdown ?? {},
          source_breakdown: data.source_breakdown ?? {},
        });
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load analytics');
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

  getRecommendationClass(type: 'success' | 'warning' | 'info'): string {
    switch (type) {
      case 'success': return 'alert-success';
      case 'warning': return 'alert-warning';
      case 'info': return 'alert-info';
    }
  }

  getRecommendationIcon(type: 'success' | 'warning' | 'info'): string {
    switch (type) {
      case 'success': return '✓';
      case 'warning': return '⚠';
      case 'info': return 'ℹ';
    }
  }
}
