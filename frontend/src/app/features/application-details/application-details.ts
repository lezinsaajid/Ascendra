import { CommonModule } from '@angular/common';
import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { Router, ActivatedRoute } from '@angular/router';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ApplicationService, ApplicationResponse } from '../../core/services/application.service';
import { ResumeService } from '../../core/services/resume.service';

interface TimelineStage {
  key: string;
  label: string;
  date?: string;
  notes?: string;
  status: 'completed' | 'current' | 'pending' | 'skipped';
}

interface ScreeningQuestion {
  id: string;
  question: string;
  answer: string;
}

interface Attachment {
  id: string;
  name: string;
  type: string;
  uploadDate: string;
}

@Component({
  selector: 'app-application-details',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './application-details.html',
  styleUrl: './application-details.scss',
})
export class ApplicationDetailsPage implements OnInit {
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);
  private readonly appService = inject(ApplicationService);
  private readonly resumeService = inject(ResumeService);
  private readonly fb = inject(FormBuilder);

  readonly isLoading = signal(true);
  readonly errorMessage = signal('');
  readonly isEditing = signal(false);
  readonly isSaving = signal(false);

  readonly application = signal<ApplicationResponse | null>(null);
  readonly resumes = signal<any[]>([]);

  readonly notesForm: FormGroup;
  readonly detailsForm: FormGroup;
  readonly screeningQuestionsForm: FormGroup;

  readonly notesControl = computed(() => this.notesForm.get('notes') as any);

  readonly timelineStages = signal<TimelineStage[]>([]);
  readonly screeningQuestions = signal<ScreeningQuestion[]>([]);
  readonly attachments = signal<Attachment[]>([]);

  constructor() {
    this.notesForm = this.fb.group({
      notes: '',
    });

    this.detailsForm = this.fb.group({
      company: ['', Validators.required],
      title: ['', Validators.required],
      status: ['applied', Validators.required],
      priority: ['medium', Validators.required],
      source: ['LinkedIn'],
      url: [''],
      salary_range: [''],
      notes: [''],
    });

    this.screeningQuestionsForm = this.fb.group({});
  }

  ngOnInit(): void {
    const applicationId = this.route.snapshot.paramMap.get('id');
    if (applicationId) {
      this.loadApplication(applicationId);
      this.loadResumes();
    } else {
      this.router.navigate(['/applications']);
    }
  }

  loadApplication(id: string): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    this.appService.getApplication(id).subscribe({
      next: (app) => {
        this.application.set(app);
        this.detailsForm.patchValue({
          company: app.company,
          title: app.title,
          status: app.status,
          priority: app.priority,
          source: app.source,
          url: app.url || '',
          salary_range: app.salary_range || '',
          notes: app.notes || '',
        });
        this.notesForm.patchValue({ notes: app.notes || '' });
        this.buildTimeline(app);
        this.loadMockData();
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load application');
        this.isLoading.set(false);
      },
    });
  }

  loadResumes(): void {
    this.resumeService.listResumes().subscribe({
      next: (res) => {
        this.resumes.set(res || []);
      },
      error: () => {
        // Continue without resumes
      },
    });
  }

  buildTimeline(app: ApplicationResponse): void {
    const stages: TimelineStage[] = [
      { key: 'wishlist', label: 'Wishlist', status: 'completed' },
      { key: 'applied', label: 'Applied', date: app.applied_at || undefined, status: 'completed' },
      { key: 'assessment', label: 'Assessment', status: 'pending' },
      { key: 'interview', label: 'Technical Interview', status: 'pending' },
      { key: 'hr_round', label: 'HR Round', status: 'pending' },
      { key: 'offer', label: 'Offer', status: 'pending' },
      { key: 'rejected', label: 'Rejected', status: 'skipped' },
    ];

    // Determine current stage based on application status
    const statusOrder = ['wishlist', 'applied', 'assessment', 'interview', 'hr_round', 'offer', 'rejected'];
    const currentIndex = statusOrder.indexOf(app.status);

    stages.forEach((stage, index) => {
      if (index < currentIndex) {
        stage.status = 'completed';
      } else if (index === currentIndex) {
        stage.status = 'current';
      } else {
        stage.status = 'pending';
      }

      // Skip rejected stage if not rejected
      if (stage.key === 'rejected' && app.status !== 'rejected') {
        stage.status = 'skipped';
      }
    });

    this.timelineStages.set(stages);
  }

  loadMockData(): void {
    // TODO: Load from backend when available
    this.screeningQuestions.set([
      {
        id: '1',
        question: 'Why do you want to join us?',
        answer: '',
      },
      {
        id: '2',
        question: 'Expected salary?',
        answer: '',
      },
      {
        id: '3',
        question: 'Notice period?',
        answer: '',
      },
    ]);

    this.attachments.set([]);
  }

  editApplication(): void {
    this.isEditing.set(true);
  }

  saveApplication(): void {
    const appId = this.application()?.id;
    if (!appId || this.detailsForm.invalid) {
      this.errorMessage.set('Please complete the required fields before saving.');
      return;
    }

    this.isSaving.set(true);
    this.errorMessage.set('');

    const payload = this.detailsForm.getRawValue();
    this.appService.updateApplication(appId, payload).subscribe({
      next: (updatedApp) => {
        this.application.set(updatedApp);
        this.notesForm.patchValue({ notes: updatedApp.notes || '' });
        this.buildTimeline(updatedApp);
        this.isSaving.set(false);
        this.isEditing.set(false);
      },
      error: () => {
        this.errorMessage.set('Failed to save application');
        this.isSaving.set(false);
      },
    });
  }

  cancelEdit(): void {
    const currentApp = this.application();
    if (currentApp) {
      this.detailsForm.patchValue({
        company: currentApp.company,
        title: currentApp.title,
        status: currentApp.status,
        priority: currentApp.priority,
        source: currentApp.source,
        url: currentApp.url || '',
        salary_range: currentApp.salary_range || '',
        notes: currentApp.notes || '',
      });
      this.notesForm.patchValue({ notes: currentApp.notes || '' });
    }
    this.isEditing.set(false);
  }

  deleteApplication(): void {
    if (confirm('Are you sure you want to delete this application?')) {
      const appId = this.application()?.id;
      if (appId) {
        this.appService.deleteApplication(appId).subscribe({
          next: () => {
            this.router.navigate(['/applications']);
          },
          error: () => {
            this.errorMessage.set('Failed to delete application');
          },
        });
      }
    }
  }

  changeStatus(newStatus: string): void {
    const appId = this.application()?.id;
    if (appId) {
      this.appService.updateApplication(appId, { status: newStatus }).subscribe({
        next: () => {
          this.loadApplication(appId);
        },
        error: () => {
          this.errorMessage.set('Failed to update status');
        },
      });
    }
  }

  saveNotes(): void {
    // TODO: Save notes to backend
    console.log('Saving notes:', this.notesForm.value.notes);
  }

  saveScreeningQuestion(questionId: string): void {
    // TODO: Save screening question to backend
    console.log('Saving question:', questionId);
  }

  addAttachment(): void {
    // TODO: Implement file upload
    console.log('Add attachment');
  }

  deleteAttachment(attachmentId: string): void {
    // TODO: Implement delete attachment
    console.log('Delete attachment:', attachmentId);
  }

  copyJobDescription(): void {
    const jd = this.application()?.notes || '';
    navigator.clipboard.writeText(jd);
  }

  getPriorityClass(priority: string): string {
    switch (priority) {
      case 'high': return 'badge-error';
      case 'medium': return 'badge-warning';
      case 'low': return 'badge-success';
      default: return 'badge-ghost';
    }
  }

  getStatusClass(status: string): string {
    switch (status) {
      case 'wishlist': return 'badge-neutral';
      case 'applied': return 'badge-info';
      case 'assessment': return 'badge-warning';
      case 'interview': return 'badge-primary';
      case 'hr_round': return 'badge-secondary';
      case 'offer': return 'badge-success';
      case 'rejected': return 'badge-error';
      default: return 'badge-ghost';
    }
  }

  formatDate(dateString: string): string {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString();
  }

  goBack(): void {
    this.router.navigate(['/applications']);
  }
}
