import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { ApplicationResponse, ActivityLogResponse, ApplicationService } from '../../core/services/application.service';

const ACTIVITY_ICONS: Record<string, string> = {
  application_created: 'fa-plus-circle',
  application_updated: 'fa-edit',
  application_deleted: 'fa-trash',
  status_changed: 'fa-exchange-alt',
};

const ACTIVITY_COLORS: Record<string, string> = {
  application_created: 'text-success',
  application_updated: 'text-info',
  application_deleted: 'text-error',
  status_changed: 'text-warning',
};

@Component({
  selector: 'app-activity',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './activity.html',
  styleUrl: './activity.scss',
})
export class ActivityPage {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly appService = inject(ApplicationService);

  readonly application = signal<ApplicationResponse | null>(null);
  readonly activities = signal<ActivityLogResponse[]>([]);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  ngOnInit(): void {
    const applicationId = this.route.snapshot.paramMap.get('id');
    if (!applicationId) {
      this.errorMessage.set('Application ID not provided');
      this.isLoading.set(false);
      return;
    }

    this.loadActivity(applicationId);
  }

  loadActivity(applicationId: string): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    // Load application details
    this.appService.getApplication(applicationId).subscribe({
      next: (app) => {
        this.application.set(app);
        // Load activity logs
        this.appService.getActivity(applicationId).subscribe({
          next: (logs) => {
            this.activities.set(logs);
            this.isLoading.set(false);
          },
          error: (err) => {
            this.errorMessage.set(err.error?.detail || 'Failed to load activity logs');
            this.isLoading.set(false);
          },
        });
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load application');
        this.isLoading.set(false);
      },
    });
  }

  getActivityIcon(activityType: string): string {
    return ACTIVITY_ICONS[activityType] ?? 'fa-circle';
  }

  getActivityColor(activityType: string): string {
    return ACTIVITY_COLORS[activityType] ?? 'text-neutral';
  }

  formatActivityType(activityType: string): string {
    return activityType
      .replace(/_/g, ' ')
      .replace(/\b\w/g, (c) => c.toUpperCase());
  }

  formatDate(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString();
  }

  goBack(): void {
    this.router.navigate(['/applications']);
  }
}
