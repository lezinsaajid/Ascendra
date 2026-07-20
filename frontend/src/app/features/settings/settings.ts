import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../core/auth/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './settings.html',
  styleUrl: './settings.scss',
})
export class SettingsPage {
  private readonly authService = inject(AuthService);
  private readonly router = inject(Router);

  readonly currentUser = this.authService.currentUser;
  readonly isSaving = signal(false);
  readonly errorMessage = signal('');
  readonly successMessage = signal('');

  // Settings form
  settings = {
    emailNotifications: true,
    weeklyDigest: true,
    interviewReminders: true,
    followUpReminders: true,
    theme: 'dark',
  };

  logout(): void {
    this.authService.logout().subscribe({
      next: () => {
        this.router.navigate(['/login']);
      },
      error: () => {
        this.router.navigate(['/login']);
      },
    });
  }

  saveSettings(): void {
    this.isSaving.set(true);
    this.errorMessage.set('');
    this.successMessage.set('');

    // TODO: Save settings to backend when API supports it
    setTimeout(() => {
      this.isSaving.set(false);
      this.successMessage.set('Settings saved successfully!');
      setTimeout(() => this.successMessage.set(''), 3000);
    }, 1000);
  }

  deleteAccount(): void {
    if (confirm('Are you sure you want to delete your account? This action cannot be undone.')) {
      // TODO: Implement account deletion when backend supports it
      this.errorMessage.set('Account deletion - TODO: Backend API needed');
    }
  }
}
