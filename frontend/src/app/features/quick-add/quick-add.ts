import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ApplicationService, ApplicationCreate } from '../../core/services/application.service';
import { ResumeService } from '../../core/services/resume.service';

@Component({
  selector: 'app-quick-add',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './quick-add.html',
  styleUrl: './quick-add.scss',
})
export class QuickAddPage {
  private readonly router = inject(Router);
  private readonly appService = inject(ApplicationService);
  private readonly resumeService = inject(ResumeService);
  private readonly fb = inject(FormBuilder);

  readonly isSaving = signal(false);
  readonly errorMessage = signal('');
  readonly resumes = signal<any[]>([]);

  readonly quickAddForm: FormGroup;

  constructor() {
    this.quickAddForm = this.fb.group({
      company: ['', Validators.required],
      title: ['', Validators.required],
      source: ['LinkedIn'],
      applied_at: [new Date().toISOString().split('T')[0]],
      status: ['applied'],
      jobDescription: [''],
      resume_id: [''],
      notes: [''],
    });

    this.loadResumes();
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

  saveQuickAdd(): void {
    if (this.quickAddForm.invalid) {
      this.quickAddForm.markAllAsTouched();
      return;
    }

    this.isSaving.set(true);
    this.errorMessage.set('');

    const formValue = this.quickAddForm.value;

    const applicationData: ApplicationCreate = {
      company: formValue.company,
      title: formValue.title,
      source: formValue.source,
      applied_at: formValue.applied_at,
      status: formValue.status,
      priority: 'medium', // Smart default
      notes: formValue.notes || `Job Description:\n${formValue.jobDescription || 'Not provided'}`,
      resume_id: formValue.resume_id || null,
    };

    this.appService.createApplication(applicationData).subscribe({
      next: () => {
        this.isSaving.set(false);
        this.router.navigate(['/pipeline'], { queryParams: { created: '1' } });
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to create application');
        this.isSaving.set(false);
      },
    });
  }

  cancel(): void {
    this.router.navigate(['/applications']);
  }

  goToFullForm(): void {
    this.router.navigate(['/applications'], { queryParams: { mode: 'create' } });
  }

  get today(): string {
    return new Date().toISOString().split('T')[0];
  }
}
