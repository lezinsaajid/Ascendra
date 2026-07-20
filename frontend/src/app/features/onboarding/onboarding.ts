import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';

interface OnboardingStep {
  title: string;
  description: string;
}

@Component({
  selector: 'app-onboarding',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './onboarding.html',
  styleUrl: './onboarding.scss',
})
export class OnboardingPage {
  private readonly router = inject(Router);
  private readonly fb = inject(FormBuilder);

  readonly currentStep = signal(0);
  readonly isLoading = signal(false);

  readonly steps: OnboardingStep[] = [
    {
      title: 'Welcome to Ascendra',
      description: 'Let\'s set up your Career OS to help you land your dream job.',
    },
    {
      title: 'Your Target Role',
      description: 'What type of role are you looking for?',
    },
    {
      title: 'Experience Level',
      description: 'How many years of experience do you have?',
    },
    {
      title: 'Location Preferences',
      description: 'Where are you looking to work?',
    },
    {
      title: 'Salary Expectations',
      description: 'What\'s your expected salary range?',
    },
    {
      title: 'You\'re All Set!',
      description: 'Your Career OS is ready to help you succeed.',
    },
  ];

  onboardingForm: FormGroup;

  constructor() {
    this.onboardingForm = this.fb.group({
      targetRole: ['', Validators.required],
      experienceLevel: ['', Validators.required],
      location: ['', Validators.required],
      salaryMin: ['', Validators.required],
      salaryMax: ['', Validators.required],
    });
  }

  get currentStepData(): OnboardingStep {
    return this.steps[this.currentStep()];
  }

  get isLastStep(): boolean {
    return this.currentStep() === this.steps.length - 1;
  }

  get isFirstStep(): boolean {
    return this.currentStep() === 0;
  }

  nextStep(): void {
    if (this.isLastStep) {
      this.completeOnboarding();
      return;
    }

    // Validate form if we're on a data collection step
    if (this.currentStep() > 0 && this.currentStep() < this.steps.length - 1) {
      if (this.onboardingForm.invalid) {
        this.onboardingForm.markAllAsTouched();
        return;
      }
    }

    this.currentStep.update(step => step + 1);
  }

  previousStep(): void {
    if (!this.isFirstStep) {
      this.currentStep.update(step => step - 1);
    }
  }

  skipOnboarding(): void {
    this.router.navigate(['/dashboard']);
  }

  completeOnboarding(): void {
    this.isLoading.set(true);

    // TODO: Save onboarding data to backend
    const onboardingData = {
      targetRole: this.onboardingForm.value.targetRole,
      experienceLevel: this.onboardingForm.value.experienceLevel,
      location: this.onboardingForm.value.location,
      salaryMin: this.onboardingForm.value.salaryMin,
      salaryMax: this.onboardingForm.value.salaryMax,
      completedAt: new Date().toISOString(),
    };

    // Save onboarding completion to localStorage
    localStorage.setItem('ascendra_onboarding_completed', 'true');
    localStorage.setItem('ascendra_onboarding_data', JSON.stringify(onboardingData));

    // Simulate API call
    setTimeout(() => {
      this.isLoading.set(false);
      this.router.navigate(['/dashboard']);
    }, 1000);
  }

  getProgress(): number {
    return ((this.currentStep() + 1) / this.steps.length) * 100;
  }

  getProgressRounded(): number {
    return Math.round(this.getProgress());
  }
}
