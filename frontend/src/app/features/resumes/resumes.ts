import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ResumeResponse, ResumeService } from '../../core/services/resume.service';

@Component({
  selector: 'app-resumes',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './resumes.html',
  styleUrl: './resumes.scss',
})
export class ResumesPage implements OnInit {
  private readonly resumeService = inject(ResumeService);

  readonly resumes = signal<ResumeResponse[]>([]);
  readonly isLoading = signal(false);
  readonly isUploading = signal(false);
  readonly errorMessage = signal('');

  // Rename state
  editingId: string | null = null;
  editName = '';

  ngOnInit(): void {
    this.loadResumes();
  }

  loadResumes(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');
    this.resumeService.listResumes().subscribe({
      next: (data) => {
        this.resumes.set(data);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load resumes');
        this.isLoading.set(false);
      },
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.uploadFile(input.files[0]);
    }
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    if (event.dataTransfer?.files && event.dataTransfer.files.length > 0) {
      this.uploadFile(event.dataTransfer.files[0]);
    }
  }

  uploadFile(file: File): void {
    this.isUploading.set(true);
    this.errorMessage.set('');
    this.resumeService.uploadResume(file).subscribe({
      next: (newResume) => {
        this.resumes.update((list) => [newResume, ...list]);
        this.isUploading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to upload file');
        this.isUploading.set(false);
      },
    });
  }

  downloadResume(id: string, filename: string): void {
    this.resumeService.downloadResume(id).subscribe({
      next: (blob) => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
        window.URL.revokeObjectURL(url);
      },
      error: () => {
        this.errorMessage.set('Failed to download resume file.');
      },
    });
  }

  startRename(resume: ResumeResponse): void {
    this.editingId = resume.id;
    // Strip extension for user-friendly name editing
    const dotIdx = resume.filename.lastIndexOf('.');
    this.editName = dotIdx !== -1 ? resume.filename.substring(0, dotIdx) : resume.filename;
  }

  saveRename(id: string): void {
    if (!this.editName.trim()) {
      return;
    }

    this.resumeService.renameResume(id, this.editName).subscribe({
      next: (updated) => {
        this.resumes.update((list) =>
          list.map((r) => (r.id === id ? updated : r))
        );
        this.cancelRename();
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to rename resume');
      },
    });
  }

  cancelRename(): void {
    this.editingId = null;
    this.editName = '';
  }

  deleteResume(id: string): void {
    if (!confirm('Are you sure you want to delete this resume?')) {
      return;
    }

    this.resumeService.deleteResume(id).subscribe({
      next: () => {
        this.resumes.update((list) => list.filter((r) => r.id !== id));
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to delete resume');
      },
    });
  }

  formatBytes(bytes: number): string {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }
}
