import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { CdkDragDrop, DragDropModule, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';
import { ApplicationResponse, ApplicationService } from '../../core/services/application.service';

type ViewMode = 'kanban' | 'list' | 'timeline';

const COLUMNS = [
  { key: 'wishlist',    label: 'Wishlist',    colorClass: 'border-t-neutral',   description: 'Save interesting roles' },
  { key: 'applied',    label: 'Applied',     colorClass: 'border-t-info',      description: 'Applications submitted' },
  { key: 'assessment', label: 'Assessment',  colorClass: 'border-t-warning',   description: 'Tests & assignments' },
  { key: 'interview',  label: 'Interview',   colorClass: 'border-t-primary',   description: 'Technical interviews' },
  { key: 'hr_round',   label: 'HR Round',    colorClass: 'border-t-secondary', description: 'Culture fit discussions' },
  { key: 'offer',      label: 'Offer',       colorClass: 'border-t-success',   description: 'Offers received' },
  { key: 'rejected',   label: 'Rejected',    colorClass: 'border-t-error',     description: 'Not moving forward' },
];

const PRIORITY_CONFIG: Record<string, { class: string; label: string; badgeClass: string }> = {
  high: { class: 'bg-error', label: 'High', badgeClass: 'badge-error' },
  medium: { class: 'bg-warning', label: 'Medium', badgeClass: 'badge-warning' },
  low: { class: 'bg-success', label: 'Low', badgeClass: 'badge-success' },
};

@Component({
  selector: 'app-kanban',
  standalone: true,
  imports: [CommonModule, DragDropModule, RouterLink],
  templateUrl: './kanban.html',
  styleUrl: './kanban.scss',
})
export class KanbanPage implements OnInit {
  private readonly appService = inject(ApplicationService);
  private readonly route = inject(ActivatedRoute);

  readonly columns = COLUMNS;
  readonly columnIds = COLUMNS.map(c => c.key);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');

  // View mode
  readonly viewMode = signal<ViewMode>('kanban');

  // Map from status key to list of applications
  boards: Record<string, ApplicationResponse[]> = {};
  readonly allApplications = signal<ApplicationResponse[]>([]);

  ngOnInit(): void {
    const created = this.route.snapshot.queryParamMap.get('created');
    if (created === '1' || created === 'true') {
      this.successMessage.set('Application created successfully.');
    }
    this.initBoards();
    this.loadApplications();
  }

  initBoards(): void {
    COLUMNS.forEach(col => (this.boards[col.key] = []));
  }

  loadApplications(): void {
    this.isLoading.set(true);
    this.appService.listApplications({ limit: 200 }).subscribe({
      next: (res) => {
        this.allApplications.set(res.items);
        // Reset boards
        this.initBoards();
        // Distribute apps across columns
        res.items.forEach(app => {
          if (this.boards[app.status] !== undefined) {
            this.boards[app.status].push(app);
          }
        });
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load pipeline');
        this.isLoading.set(false);
      },
    });
  }

  setViewMode(mode: ViewMode): void {
    this.viewMode.set(mode);
  }

  onCardDrop(event: CdkDragDrop<ApplicationResponse[]>, newStatus: string): void {
    if (event.previousContainer === event.container) {
      moveItemInArray(event.container.data, event.previousIndex, event.currentIndex);
    } else {
      const app = event.previousContainer.data[event.previousIndex];
      transferArrayItem(
        event.previousContainer.data,
        event.container.data,
        event.previousIndex,
        event.currentIndex,
      );
      // PATCH the status on the backend and log activity
      this.appService.updateApplication(app.id, { status: newStatus }).subscribe({
        error: () => {
          // Rollback optimistic update on failure
          transferArrayItem(
            event.container.data,
            event.previousContainer.data,
            event.currentIndex,
            event.previousIndex,
          );
        },
      });
    }
  }

  getPriorityConfig(priority: string) {
    return PRIORITY_CONFIG[priority] || { class: 'bg-neutral', label: 'Normal', badgeClass: 'badge-neutral' };
  }

  getColumnCount(key: string): number {
    return this.boards[key]?.length ?? 0;
  }

  getDaysAgo(dateString: string | null): string {
    if (!dateString) return 'Not applied';
    const date = new Date(dateString);
    const now = new Date();
    const days = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));
    
    if (days === 0) return 'today';
    if (days === 1) return 'yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return `${Math.floor(days / 30)} months ago`;
  }

  getNextAction(status: string): string {
    const nextActions: Record<string, string> = {
      wishlist: 'Apply to this role',
      applied: 'Wait for response or follow up',
      assessment: 'Complete assessment',
      interview: 'Prepare for interview',
      hr_round: 'Prepare for HR discussion',
      offer: 'Review and negotiate',
      rejected: 'Apply to similar roles',
    };
    return nextActions[status] || 'Update status';
  }

  getFollowUpStatus(app: ApplicationResponse): { needsFollowUp: boolean; daysUntil: number } {
    if (!app.applied_at || app.status !== 'applied') {
      return { needsFollowUp: false, daysUntil: 0 };
    }
    
    const appliedDate = new Date(app.applied_at);
    const daysSinceApplied = Math.floor((Date.now() - appliedDate.getTime()) / (1000 * 60 * 60 * 24));
    const followUpThreshold = 7;
    
    return {
      needsFollowUp: daysSinceApplied >= followUpThreshold,
      daysUntil: followUpThreshold - daysSinceApplied,
    };
  }

  getFilteredApplications(): ApplicationResponse[] {
    // For list view, return all applications sorted by date
    return this.allApplications().sort((a, b) => {
      const dateA = a.applied_at ? new Date(a.applied_at).getTime() : 0;
      const dateB = b.applied_at ? new Date(b.applied_at).getTime() : 0;
      return dateB - dateA;
    });
  }

  getTimelineApplications(): ApplicationResponse[] {
    // For timeline view, return all applications sorted by date (newest first)
    return this.allApplications().sort((a, b) => {
      const dateA = a.applied_at ? new Date(a.applied_at).getTime() : 0;
      const dateB = b.applied_at ? new Date(b.applied_at).getTime() : 0;
      return dateB - dateA;
    });
  }

  getTimelineDate(app: ApplicationResponse): string {
    if (!app.applied_at) return 'No date';
    const date = new Date(app.applied_at);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  getTimelineStatusColor(status: string): string {
    const colorMap: Record<string, string> = {
      wishlist: 'bg-neutral',
      applied: 'bg-info',
      assessment: 'bg-warning',
      interview: 'bg-primary',
      hr_round: 'bg-secondary',
      offer: 'bg-success',
      rejected: 'bg-error',
    };
    return colorMap[status] || 'bg-neutral';
  }
}
