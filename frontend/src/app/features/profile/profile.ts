import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormGroup, FormBuilder, Validators } from '@angular/forms';
import { AuthService } from '../../core/auth/auth.service';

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
  private readonly authService = inject(AuthService);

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
    
    // Load demo profile data based on logged-in user
    const currentUser = this.authService.currentUser();
    const email = currentUser?.email || '';
    
    // Demo profile data for seeded users
    const demoProfiles: Record<string, any> = {
      'miya@gmail.com': {
        fullName: 'Miya Sharma',
        email: 'miya@gmail.com',
        phone: '+91 98765 43210',
        location: 'Bangalore, India',
        targetRoles: ['Associate Product Manager', 'Product Analyst', 'Product Operations'],
        preferredLocations: ['Bangalore', 'Mumbai', 'Remote'],
        salaryMin: '25',
        salaryMax: '45',
        yearsOfExperience: 2,
        linkedIn: 'linkedin.com/in/miya-sharma',
        github: 'github.com/miya-sharma',
        portfolio: 'miya-sharma.dev',
        technicalSkills: 'Product Management, SQL, Python, Data Analysis, A/B Testing, User Research, Agile, Jira, Figma',
        softSkills: 'Communication, Leadership, Problem Solving, Team Collaboration, Critical Thinking'
      },
      'liya@gmail.com': {
        fullName: 'Liya Patel',
        email: 'liya@gmail.com',
        phone: '+91 98765 43211',
        location: 'Bangalore, India',
        targetRoles: ['Product Analyst', 'Business Analyst', 'Data Analyst'],
        preferredLocations: ['Bangalore', 'Hyderabad', 'Remote'],
        salaryMin: '20',
        salaryMax: '35',
        yearsOfExperience: 1.5,
        linkedIn: 'linkedin.com/in/liya-patel',
        github: 'github.com/liya-patel',
        portfolio: 'liya-patel.dev',
        technicalSkills: 'SQL, Python, Tableau, Power BI, Data Analysis, Product Analytics, Fintech, Payments',
        softSkills: 'Analytical Thinking, Communication, Team Collaboration, Problem Solving'
      }
    };

    const profileData = demoProfiles[email] || {
      fullName: currentUser?.full_name || '',
      email: email,
      phone: '',
      location: '',
      targetRoles: [],
      preferredLocations: [],
      salaryMin: '',
      salaryMax: '',
      yearsOfExperience: 0,
      linkedIn: '',
      github: '',
      portfolio: '',
      technicalSkills: '',
      softSkills: ''
    };

    // Populate form
    this.profileForm.patchValue(profileData);

    // Populate demo education
    if (email === 'miya@gmail.com') {
      this.education.set([
        {
          institution: 'Indian Institute of Technology (IIT) Bombay',
          degree: 'Bachelor of Technology',
          field: 'Computer Science',
          startYear: '2018',
          endYear: '2022'
        }
      ]);
      this.workExperience.set([
        {
          company: 'TechFin Solutions',
          role: 'Associate Product Intern',
          startDate: '2022-07',
          endDate: '2023-01',
          current: false
        },
        {
          company: 'DataDriven Corp',
          role: 'Business Analyst Intern',
          startDate: '2021-06',
          endDate: '2021-12',
          current: false
        }
      ]);
      this.certifications.set([
        {
          name: 'Google Analytics Certified',
          issuer: 'Google',
          date: '2023-03'
        },
        {
          name: 'AWS Certified Cloud Practitioner',
          issuer: 'Amazon Web Services',
          date: '2022-11'
        }
      ]);
    } else if (email === 'liya@gmail.com') {
      this.education.set([
        {
          institution: 'National Institute of Technology (NIT) Trichy',
          degree: 'Bachelor of Engineering',
          field: 'Information Technology',
          startYear: '2019',
          endYear: '2023'
        }
      ]);
      this.workExperience.set([
        {
          company: 'PayTech Solutions',
          role: 'Data Analyst',
          startDate: '2023-02',
          endDate: '',
          current: true
        }
      ]);
      this.certifications.set([
        {
          name: 'Tableau Desktop Specialist',
          issuer: 'Tableau',
          date: '2023-06'
        }
      ]);
    }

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

    // Simulate save (backend integration pending)
    setTimeout(() => {
      this.isSaving.set(false);
      this.successMessage.set('Profile saved successfully!');
      setTimeout(() => this.successMessage.set(''), 3000);
    }, 500);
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
