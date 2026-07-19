import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormGroup, FormBuilder, Validators } from '@angular/forms';

interface Education {
  institution: string;
  degree: string;
  field: string;
  startYear: string;
  endYear: string;
}

interface WorkExperience {
  company: string;
  role: string;
  startDate: string;
  endDate: string;
  current: boolean;
}

interface Certification {
  name: string;
  issuer: string;
  date: string;
}

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './profile.html',
  styleUrl: './profile.scss',
})
export class ProfilePage implements OnInit {
  private readonly fb = inject(FormBuilder);

  readonly isLoading = signal(false);
  readonly isSaving = signal(false);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');

  // Profile form
  profileForm: FormGroup;

  // Arrays for dynamic sections
  readonly education = signal<Education[]>([]);
  readonly workExperience = signal<WorkExperience[]>([]);
  readonly certifications = signal<Certification[]>([]);

  // Editing states
  readonly editingEducation = signal<number | null>(null);
  readonly editingExperience = signal<number | null>(null);
  readonly editingCertification = signal<number | null>(null);

  constructor() {
    this.profileForm = this.fb.group({
      // Personal Details
      fullName: ['', Validators.required],
      email: ['', [Validators.required, Validators.email]],
      phone: [''],
      location: ['', Validators.required],

      // Career Preferences
      targetRoles: [[]],
      preferredLocations: [[]],
      salaryMin: [''],
      salaryMax: [''],
      yearsOfExperience: [0, Validators.min(0)],

      // Portfolio
      linkedIn: [''],
      github: [''],
      portfolio: [''],

      // Skills
      technicalSkills: [''],
      softSkills: [''],
    });
  }

  ngOnInit(): void {
    this.loadProfile();
  }

  loadProfile(): void {
    this.isLoading.set(true);
    // TODO: Load from backend API when available
    // For now, initialize with empty data
    this.isLoading.set(false);
  }

  saveProfile(): void {
    if (this.profileForm.invalid) {
      this.errorMessage.set('Please fill in all required fields');
      return;
    }

    this.isSaving.set(true);
    this.errorMessage.set('');
    this.successMessage.set('');

    // TODO: Save to backend API when available
    setTimeout(() => {
      this.isSaving.set(false);
      this.successMessage.set('Profile saved successfully!');
      setTimeout(() => this.successMessage.set(''), 3000);
    }, 1000);
  }

  // Education methods
  addEducation(): void {
    this.education.update(eds => [...eds, {
      institution: '',
      degree: '',
      field: '',
      startYear: '',
      endYear: '',
    }]);
    this.editingEducation.set(this.education().length - 1);
  }

  saveEducation(index: number): void {
    this.editingEducation.set(null);
  }

  removeEducation(index: number): void {
    this.education.update(eds => eds.filter((_, i) => i !== index));
  }

  // Work Experience methods
  addExperience(): void {
    this.workExperience.update(exp => [...exp, {
      company: '',
      role: '',
      startDate: '',
      endDate: '',
      current: false,
    }]);
    this.editingExperience.set(this.workExperience().length - 1);
  }

  saveExperience(index: number): void {
    this.editingExperience.set(null);
  }

  removeExperience(index: number): void {
    this.workExperience.update(exp => exp.filter((_, i) => i !== index));
  }

  // Certification methods
  addCertification(): void {
    this.certifications.update(certs => [...certs, {
      name: '',
      issuer: '',
      date: '',
    }]);
    this.editingCertification.set(this.certifications().length - 1);
  }

  saveCertification(index: number): void {
    this.editingCertification.set(null);
  }

  removeCertification(index: number): void {
    this.certifications.update(certs => certs.filter((_, i) => i !== index));
  }

  // Helper methods
  getSkillsArray(value: string): string[] {
    return value ? value.split(',').map(s => s.trim()).filter(s => s) : [];
  }

  formatSalaryRange(): string {
    const min = this.profileForm.get('salaryMin')?.value;
    const max = this.profileForm.get('salaryMax')?.value;
    if (min && max) return `$${min}k - $${max}k`;
    if (min) return `$${min}k+`;
    if (max) return `Up to $${max}k`;
    return 'Not specified';
  }
}
