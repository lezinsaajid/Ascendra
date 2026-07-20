import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ResumeResponse, ResumeService } from '../../core/services/resume.service';

interface ResumeWithMetrics extends ResumeResponse {
  // TODO: Add these fields when backend supports them
  isDefault?: boolean;
  labels?: string[];
  applicationCount?: number;
  responseRate?: number;
  interviewRate?: number;
  lastUsed?: string;
}

@Component({
  selector: 'app-resumes',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './resumes.html',
  styleUrl: './resumes.scss',
})
export class ResumesPage implements OnInit {
  private readonly resumeService = inject(ResumeService);

  readonly resumes = signal<ResumeWithMetrics[]>([]);
  readonly isLoading = signal(false);
  readonly isUploading = signal(false);
  readonly errorMessage = signal('');

  // Computed properties for template
  readonly defaultResumes = computed(() => this.resumes().filter(r => r.isDefault));
  readonly otherResumes = computed(() => this.resumes().filter(r => !r.isDefault));
  readonly hasDefaultResume = computed(() => this.resumes().some(r => r.isDefault));

  // Rename state
  editingId: string | null = null;
  editName = '';

  // Preview state
  readonly previewingId = signal<string | null>(null);
  previewUrl: string | null = null;

  // Label editing state
  editingLabelsId: string | null = null;
  newLabel: string = '';

  ngOnInit(): void {
    this.loadResumes();
  }

  loadResumes(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');
    this.resumeService.listResumes().subscribe({
      next: (data) => {
        // TODO: Enhance with metrics when backend supports it
        this.resumes.set(data.map(resume => ({
          ...resume,
          isDefault: false, // TODO: Get from backend
          labels: [], // TODO: Get from backend
          applicationCount: 0, // TODO: Calculate from applications
          responseRate: 0, // TODO: Calculate from applications
          interviewRate: 0, // TODO: Calculate from applications
          lastUsed: resume.created_at, // TODO: Get from backend
        })));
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
        this.resumes.update((list) => [{
          ...newResume,
          isDefault: false,
          labels: [],
          applicationCount: 0,
          responseRate: 0,
          interviewRate: 0,
          lastUsed: newResume.created_at,
        }, ...list]);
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

  setAsDefault(id: string): void {
    // TODO: Implement when backend supports default resume
    this.errorMessage.set('Setting default resume - TODO: Backend API needed');
  }

  startRename(resume: ResumeWithMetrics): void {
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
          list.map((r) => (r.id === id ? { ...r, ...updated } : r))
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

  getTimeAgo(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const days = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));
    
    if (days === 0) return 'today';
    if (days === 1) return 'yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return `${Math.floor(days / 30)} months ago`;
  }

  getFileIcon(filename: string): string {
    const ext = filename.split('.').pop()?.toLowerCase();
    switch (ext) {
      case 'pdf': return '📄';
      case 'docx':
      case 'doc': return '📝';
      default: return '📎';
    }
  }

  previewResume(id: string): void {
    // TODO: Implement proper preview when backend supports it
    // For now, download the file
    const resume = this.resumes().find(r => r.id === id);
    if (resume) {
      this.downloadResume(id, resume.filename);
    }
  }

  closePreview(): void {
    this.previewingId.set(null);
    if (this.previewUrl) {
      window.URL.revokeObjectURL(this.previewUrl);
      this.previewUrl = null;
    }
  }

  startEditingLabels(id: string): void {
    this.editingLabelsId = id;
    this.newLabel = '';
  }

  addLabel(id: string): void {
    if (!this.newLabel.trim()) return;

    this.resumes.update(list =>
      list.map(r => {
        if (r.id === id) {
          const updatedLabels = [...(r.labels || []), this.newLabel.trim()];
          return { ...r, labels: updatedLabels };
        }
        return r;
      })
    );

    // TODO: Save to backend when API supports labels
    this.newLabel = '';
  }

  removeLabel(resumeId: string, label: string): void {
    this.resumes.update(list =>
      list.map(r => {
        if (r.id === resumeId) {
          const updatedLabels = (r.labels || []).filter(l => l !== label);
          return { ...r, labels: updatedLabels };
        }
        return r;
      })
    );

    // TODO: Save to backend when API supports labels
  }

  stopEditingLabels(): void {
    this.editingLabelsId = null;
    this.newLabel = '';
  }

  getVersionLabel(resume: ResumeWithMetrics): string {
    // TODO: Implement proper version tracking when backend supports it
    const labels = resume.labels || [];
    if (labels.length === 0) return 'v1.0';
    return labels[0] || 'v1.0';
  }
}
