import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApplicationResponse, ApplicationService, ApplicationFilters, ApplicationCreate, ApplicationUpdate } from '../../core/services/application.service';

export const STATUS_OPTIONS = ['wishlist','applied','assessment','interview','hr_round','offer','rejected'];
export const PRIORITY_OPTIONS = ['high','medium','low'];
export const SOURCE_OPTIONS = ['linkedin','indeed','glassdoor','company_website','referral','recruiter','other'];

const STATUS_BADGES: Record<string, string> = {
  wishlist: 'badge-neutral',
  applied: 'badge-info',
  assessment: 'badge-warning',
  interview: 'badge-primary',
  hr_round: 'badge-secondary',
  offer: 'badge-success',
  rejected: 'badge-error',
};

@Component({
  selector: 'app-applications',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule, RouterLink],
  templateUrl: './applications.html',
  styleUrl: './applications.scss',
})
export class ApplicationsPage implements OnInit {
  private readonly appService = inject(ApplicationService);
  private readonly route = inject(ActivatedRoute);

  readonly applications = signal<ApplicationResponse[]>([]);
  readonly isLoading = signal(false);
  readonly totalCount = signal(0);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');

  // Filter state
  searchQuery = '';
  statusFilter = '';
  priorityFilter = '';
  sourceFilter = '';

  // Modal state
  showModal = false;
  isEditing = false;
  isSaving = false;
  editingId: string | null = null;
  form = this.blankForm();

  // Tag input
  tagInput = '';

  readonly statusOptions = STATUS_OPTIONS;
  readonly priorityOptions = PRIORITY_OPTIONS;
  readonly sourceOptions = SOURCE_OPTIONS;

  ngOnInit(): void {
    const created = this.route.snapshot.queryParamMap.get('created');
    if (created === '1' || created === 'true') {
      this.successMessage.set('Application created successfully.');
    }
    this.loadApplications();
  }

  blankForm() {
    return {
      company: '',
      title: '',
      status: 'wishlist',
      priority: 'medium',
      source: 'other',
      url: '',
      salary_range: '',
      notes: '',
      resume_id: null as string | null,
      applied_at: null as string | null,
      tags: [] as string[],
    };
  }

  loadApplications(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    const filters: ApplicationFilters = {};
    if (this.searchQuery.trim()) filters.search = this.searchQuery.trim();
    if (this.statusFilter) filters.status = this.statusFilter;
    if (this.priorityFilter) filters.priority = this.priorityFilter;
    if (this.sourceFilter) filters.source = this.sourceFilter;

    this.appService.listApplications(filters).subscribe({
      next: (res) => {
        this.applications.set(res.items);
        this.totalCount.set(res.total);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load applications');
        this.isLoading.set(false);
      },
    });
  }

  openCreate(): void {
    this.isEditing = false;
    this.editingId = null;
    this.form = this.blankForm();
    this.tagInput = '';
    this.showModal = true;
  }

  openEdit(app: ApplicationResponse): void {
    this.isEditing = true;
    this.editingId = app.id;
    this.form = {
      company: app.company,
      title: app.title,
      status: app.status,
      priority: app.priority,
      source: app.source,
      url: app.url || '',
      salary_range: app.salary_range || '',
      notes: app.notes || '',
      resume_id: app.resume_id,
      applied_at: app.applied_at,
      tags: app.tags.map(t => t.tag),
    };
    this.tagInput = '';
    this.showModal = true;
  }

  addTag(): void {
    const val = this.tagInput.trim();
    if (val && !this.form.tags.includes(val)) {
      this.form.tags = [...this.form.tags, val];
    }
    this.tagInput = '';
  }

  removeTag(tag: string): void {
    this.form.tags = this.form.tags.filter(t => t !== tag);
  }

  saveApplication(): void {
    if (!this.form.company.trim() || !this.form.title.trim()) return;

    this.isSaving = true;
    const payload: ApplicationCreate | ApplicationUpdate = {
      company: this.form.company.trim(),
      title: this.form.title.trim(),
      status: this.form.status,
      priority: this.form.priority,
      source: this.form.source,
      url: this.form.url || undefined,
      salary_range: this.form.salary_range || undefined,
      notes: this.form.notes || undefined,
      resume_id: this.form.resume_id || undefined,
      applied_at: this.form.applied_at || undefined,
      tags: this.form.tags,
    };

    const obs$ = this.isEditing && this.editingId
      ? this.appService.updateApplication(this.editingId, payload as ApplicationUpdate)
      : this.appService.createApplication(payload as ApplicationCreate);

    obs$.subscribe({
      next: () => {
        this.isSaving = false;
        this.showModal = false;
        this.successMessage.set(this.isEditing ? 'Application updated successfully.' : 'Application created successfully.');
        this.loadApplications();
      },
      error: (err) => {
        this.isSaving = false;
        this.errorMessage.set(err.error?.detail || 'Failed to save application');
      },
    });
  }

  deleteApplication(id: string, company: string): void {
    if (!confirm(`Archive application for "${company}"?`)) return;
    this.appService.deleteApplication(id).subscribe({
      next: () => this.loadApplications(),
      error: () => this.errorMessage.set('Failed to delete application'),
    });
  }

  getStatusBadge(status: string): string {
    return STATUS_BADGES[status] ?? 'badge-neutral';
  }

  formatLabel(value: string): string {
    return value.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase());
  }

  onTagKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter') {
      event.preventDefault();
      this.addTag();
    }
  }
}
