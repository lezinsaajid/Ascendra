import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { CdkDragDrop, DragDropModule, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';
import { ApplicationResponse, ApplicationService } from '../../core/services/application.service';

const COLUMNS = [
  { key: 'wishlist',    label: 'Wishlist',    colorClass: 'border-t-neutral',   description: 'Save interesting roles' },
  { key: 'applied',    label: 'Applied',     colorClass: 'border-t-info',      description: 'Applications submitted' },
  { key: 'assessment', label: 'Assessment',  colorClass: 'border-t-warning',   description: 'Tests & assignments' },
  { key: 'interview',  label: 'Interview',   colorClass: 'border-t-primary',   description: 'Technical interviews' },
  { key: 'hr_round',   label: 'HR Round',    colorClass: 'border-t-secondary', description: 'Culture fit discussions' },
  { key: 'offer',      label: 'Offer',       colorClass: 'border-t-success',   description: 'Offers received' },
  { key: 'rejected',   label: 'Rejected',    colorClass: 'border-t-error',     description: 'Not moving forward' },
];

const PRIORITY_DOT: Record<string, string> = {
  high: 'bg-error',
  medium: 'bg-warning',
  low: 'bg-success',
};

@Component({
  selector: 'app-kanban',
  standalone: true,
  imports: [CommonModule, DragDropModule],
  templateUrl: './kanban.html',
  styleUrl: './kanban.scss',
})
export class KanbanPage implements OnInit {
  private readonly appService = inject(ApplicationService);

  readonly columns = COLUMNS;
  readonly columnIds = COLUMNS.map(c => c.key);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  // Map from status key to list of applications
  boards: Record<string, ApplicationResponse[]> = {};

  ngOnInit(): void {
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
        this.errorMessage.set(err.error?.detail || 'Failed to load Kanban board');
        this.isLoading.set(false);
      },
    });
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

  getPriorityDot(priority: string): string {
    return PRIORITY_DOT[priority] ?? 'bg-neutral';
  }

  getColumnCount(key: string): number {
    return this.boards[key]?.length ?? 0;
  }

  getDaysAgo(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const days = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));
    
    if (days === 0) return 'today';
    if (days === 1) return 'yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return `${Math.floor(days / 30)} months ago`;
  }
}
