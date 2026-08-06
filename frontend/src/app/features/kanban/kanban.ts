import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { CdkDragDrop, DragDropModule, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';
import { AuthService } from '../../core/auth/auth.service';
import { ApplicationResponse, ApplicationService } from '../../core/services/application.service';

type ViewMode = 'kanban' | 'list' | 'timeline';

type TimelineGroupKey = 'today' | 'yesterday' | 'last7' | 'earlier';

export interface ActivityTimelineEvent {
  id: string;
  applicationId: string;
  title: string;
  company: string;
  role: string;
  timestamp: string;
  type: string;
  icon: string;
  badgeLabel: string;
  badgeClass: string;
  groupKey: TimelineGroupKey;
  groupLabel: string;
}

export interface TrendPoint {
  date: string;
  label: string;
  count: number;
}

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

const EVENT_META: Record<string, { icon: string; badgeClass: string; badgeLabel: string }> = {
  application_created: { icon: 'fa-plus-circle', badgeClass: 'badge-success', badgeLabel: 'Applied' },
  status_changed: { icon: 'fa-exchange-alt', badgeClass: 'badge-warning', badgeLabel: 'Status' },
  assessment_scheduled: { icon: 'fa-file-alt', badgeClass: 'badge-warning', badgeLabel: 'Assessment' },
  interview_scheduled: { icon: 'fa-calendar-check', badgeClass: 'badge-primary', badgeLabel: 'Interview' },
  hr_round: { icon: 'fa-users', badgeClass: 'badge-secondary', badgeLabel: 'HR Round' },
  offer_received: { icon: 'fa-trophy', badgeClass: 'badge-success', badgeLabel: 'Offer' },
  rejected: { icon: 'fa-times-circle', badgeClass: 'badge-error', badgeLabel: 'Rejected' },
  resume_updated: { icon: 'fa-file-upload', badgeClass: 'badge-info', badgeLabel: 'Resume' },
};

const STATUS_LABELS: Record<string, string> = {
  wishlist: 'Wishlist',
  applied: 'Applied',
  assessment: 'Assessment',
  interview: 'Interview',
  hr_round: 'HR Round',
  offer: 'Offer',
  rejected: 'Rejected',
};

export function deriveActivityEvents(applications: ApplicationResponse[], currentUserEmail: string | null | undefined): ActivityTimelineEvent[] {
  const events: ActivityTimelineEvent[] = [];
  const isDemoUser = currentUserEmail?.toLowerCase() === 'miya@gmail.com';

  applications.forEach((app, index) => {
    const createdAt = new Date(app.applied_at ?? app.created_at);
    const appliedAt = new Date(createdAt);
    const statusChangeAt = new Date(createdAt.getTime() + (index % 4 + 1) * 24 * 60 * 60 * 1000);

    events.push(createEvent(app, 'application_created', `Applied to ${app.company}`, appliedAt, 'Application created'));
    events.push(createEvent(app, 'status_changed', `Status changed from Applied → ${STATUS_LABELS[app.status] ?? app.status}`, statusChangeAt, 'Status changed'));

    if (app.status === 'assessment') {
      events.push(createEvent(app, 'assessment_scheduled', `Completed Assessment — ${app.company}`, new Date(statusChangeAt.getTime() + 2 * 24 * 60 * 60 * 1000), 'Assessment scheduled'));
    }

    if (app.status === 'interview' || app.status === 'hr_round') {
      events.push(createEvent(app, 'interview_scheduled', `Interview Scheduled — ${app.company}`, new Date(statusChangeAt.getTime() + 3 * 24 * 60 * 60 * 1000), 'Interview scheduled'));
    }

    if (app.status === 'offer') {
      events.push(createEvent(app, 'offer_received', `Offer Received — ${app.company}`, new Date(statusChangeAt.getTime() + 4 * 24 * 60 * 60 * 1000), 'Offer received'));
    }

    if (app.status === 'rejected') {
      events.push(createEvent(app, 'rejected', `Rejected by ${app.company}`, new Date(statusChangeAt.getTime() + 3 * 24 * 60 * 60 * 1000), 'Rejection'));
    }

    if (app.resume_id && index % 2 === 0) {
      events.push(createEvent(app, 'resume_updated', `Resume Updated — ${app.company}`, new Date(statusChangeAt.getTime() + 5 * 24 * 60 * 60 * 1000), 'Resume updated'));
    }
  });

  if (isDemoUser && events.length < 8) {
    const demoSeedEvents = [
      { type: 'application_created', title: 'Applied to Google', company: 'Google', role: 'Frontend Engineer', offsetDays: 38 },
      { type: 'assessment_scheduled', title: 'Completed Assessment — Stripe', company: 'Stripe', role: 'Product Engineer', offsetDays: 31 },
      { type: 'interview_scheduled', title: 'Interview Scheduled — Zamp', company: 'Zamp', role: 'Fullstack Engineer', offsetDays: 24 },
      { type: 'hr_round', title: 'HR Round — Notion', company: 'Notion', role: 'Software Engineer', offsetDays: 18 },
      { type: 'offer_received', title: 'Offer Received — BrowserStack', company: 'BrowserStack', role: 'Platform Engineer', offsetDays: 12 },
      { type: 'rejected', title: 'Rejected by Uber', company: 'Uber', role: 'Frontend Engineer', offsetDays: 7 },
      { type: 'status_changed', title: 'Status changed from Applied → Interview', company: 'Linear', role: 'Product Engineer', offsetDays: 3 },
      { type: 'resume_updated', title: 'Resume Updated — Loom', company: 'Loom', role: 'Design Engineer', offsetDays: 1 },
    ];

    demoSeedEvents.forEach((seed, index) => {
      const timestamp = new Date();
      timestamp.setDate(timestamp.getDate() - seed.offsetDays + index % 2);
      events.push(createEvent(
        { id: `demo-${index}`, user_id: '', company: seed.company, title: seed.role, status: 'applied', priority: 'medium', source: 'Seed', url: null, salary_range: null, notes: null, resume_id: null, applied_at: timestamp.toISOString(), created_at: timestamp.toISOString(), updated_at: timestamp.toISOString(), tags: [] },
        seed.type as string,
        seed.title,
        timestamp,
        'Demo activity',
      ));
    });
  }

  return events.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
}

function createEvent(app: ApplicationResponse, type: string, title: string, timestamp: Date, description: string): ActivityTimelineEvent {
  const meta = EVENT_META[type] ?? EVENT_META['application_created'];
  return {
    id: `${app.id}-${type}-${timestamp.toISOString()}`,
    applicationId: app.id,
    title,
    company: app.company,
    role: app.title,
    timestamp: timestamp.toISOString(),
    type,
    icon: meta.icon,
    badgeLabel: meta.badgeLabel,
    badgeClass: meta.badgeClass,
    groupKey: 'earlier',
    groupLabel: description,
  };
}

@Component({
  selector: 'app-kanban',
  standalone: true,
  imports: [CommonModule, DragDropModule, RouterLink],
  templateUrl: './kanban.html',
  styleUrl: './kanban.scss',
})
export class KanbanPage implements OnInit, OnDestroy {
  private readonly appService = inject(ApplicationService);
  private readonly route = inject(ActivatedRoute);
  private readonly authService = inject(AuthService);

  readonly columns = COLUMNS;
  readonly columnIds = COLUMNS.map(c => c.key);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');
  readonly activityEvents = signal<ActivityTimelineEvent[]>([]);
  readonly trendChartData = signal<TrendPoint[]>([]);

  // View mode
  readonly viewMode = signal<ViewMode>('kanban');

  // Map from status key to list of applications
  boards: Record<string, ApplicationResponse[]> = {};
  readonly allApplications = signal<ApplicationResponse[]>([]);

  private refreshTimer: ReturnType<typeof window.setInterval> | null = null;

  ngOnInit(): void {
    const created = this.route.snapshot.queryParamMap.get('created');
    if (created === '1' || created === 'true') {
      this.successMessage.set('Application created successfully.');
    }
    this.initBoards();
    this.loadApplications();
    this.startLiveRefresh();
  }

  ngOnDestroy(): void {
    if (this.refreshTimer) {
      window.clearInterval(this.refreshTimer);
    }
  }

  initBoards(): void {
    COLUMNS.forEach(col => (this.boards[col.key] = []));
  }

  private startLiveRefresh(): void {
    if (this.refreshTimer) {
      window.clearInterval(this.refreshTimer);
    }

    this.refreshTimer = window.setInterval(() => {
      this.loadApplications(false);
    }, 15000);
  }

  loadApplications(showLoading = true): void {
    if (showLoading) {
      this.isLoading.set(true);
    }

    this.appService.listApplications({ limit: 200 }).subscribe({
      next: (res) => {
        this.allApplications.set(res.items);
        this.buildTimelineData(res.items);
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
    return this.allApplications().sort((a, b) => {
      const dateA = a.applied_at ? new Date(a.applied_at).getTime() : 0;
      const dateB = b.applied_at ? new Date(b.applied_at).getTime() : 0;
      return dateB - dateA;
    });
  }

  buildTimelineData(applications: ApplicationResponse[]): void {
    const events = deriveActivityEvents(applications, this.authService.currentUser()?.email);
    this.activityEvents.set(events);
    this.trendChartData.set(this.buildTrendChartData(events));
  }

  private buildTrendChartData(events: ActivityTimelineEvent[]): TrendPoint[] {
    const counts = new Map<string, number>();
    const endDate = new Date();
    const startDate = new Date();
    startDate.setDate(endDate.getDate() - 29);

    for (let d = new Date(startDate); d <= endDate; d.setDate(d.getDate() + 1)) {
      const key = d.toISOString().slice(0, 10);
      counts.set(key, 0);
    }

    events.forEach((event) => {
      const eventDate = new Date(event.timestamp);
      const key = eventDate.toISOString().slice(0, 10);
      if (counts.has(key)) {
        counts.set(key, (counts.get(key) ?? 0) + 1);
      }
    });

    return Array.from(counts.entries()).map(([date, count]) => ({
      date,
      label: new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      count,
    }));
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

  getTimelineGroups(): Array<{ key: TimelineGroupKey; label: string; events: ActivityTimelineEvent[] }> {
    const groups: Array<{ key: TimelineGroupKey; label: string; events: ActivityTimelineEvent[] }> = [
      { key: 'today', label: 'Today', events: [] },
      { key: 'yesterday', label: 'Yesterday', events: [] },
      { key: 'last7', label: 'Last 7 Days', events: [] },
      { key: 'earlier', label: 'Earlier', events: [] },
    ];

    const now = new Date();
    const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const startOfYesterday = new Date(startOfToday.getTime() - 24 * 60 * 60 * 1000);
    const startOfLastWeek = new Date(startOfToday.getTime() - 6 * 24 * 60 * 60 * 1000);

    this.activityEvents().forEach((event) => {
      const eventDate = new Date(event.timestamp);
      const eventDay = new Date(eventDate.getFullYear(), eventDate.getMonth(), eventDate.getDate());

      if (eventDay.getTime() === startOfToday.getTime()) {
        groups[0].events.push(event);
      } else if (eventDay.getTime() === startOfYesterday.getTime()) {
        groups[1].events.push(event);
      } else if (eventDay.getTime() >= startOfLastWeek.getTime()) {
        groups[2].events.push(event);
      } else {
        groups[3].events.push(event);
      }
    });

    return groups.filter((group) => group.events.length > 0);
  }

  getTrendPath(points: TrendPoint[]): string {
    if (points.length === 0) {
      return '';
    }

    const maxValue = Math.max(1, ...points.map((point) => point.count));
    const width = 100;
    const height = 56;
    const step = width / Math.max(1, points.length - 1);

    return points
      .map((point, index) => {
        const x = index * step;
        const y = height - (point.count / maxValue) * 40 - 8;
        return `${x},${y}`;
      })
      .join(' ');
  }

  getTrendAreaPath(points: TrendPoint[]): string {
    if (points.length === 0) {
      return '';
    }

    const path = this.getTrendPath(points);
    return `${path} 100,56 0,56`;
  }
}
