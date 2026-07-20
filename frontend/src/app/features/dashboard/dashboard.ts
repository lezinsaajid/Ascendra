import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApplicationResponse, ApplicationService } from '../../core/services/application.service';
import { AuthService } from '../../core/auth/auth.service';

interface PriorityItem {
  type: 'follow-up' | 'apply' | 'update';
  title: string;
  description: string;
  urgency: 'high' | 'medium' | 'low';
  application?: ApplicationResponse;
}

interface Interview {
  id: string;
  company: string;
  role: string;
  date: string;
  time: string;
  type: string;
  applicationId: string;
}

interface HealthMetric {
  label: string;
  value: string;
  trend: number;
  trendDirection: 'up' | 'down' | 'neutral';
}

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss',
})
export class DashboardPage implements OnInit {
  private readonly appService = inject(ApplicationService);
  private readonly authService = inject(AuthService);

  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  // User info from auth service
  readonly currentUser = this.authService.currentUser;
  readonly userName = computed(() => this.currentUser()?.full_name || this.currentUser()?.email?.split('@')[0] || 'User');
  readonly healthScore = signal(72);
  readonly healthScoreTrend = signal(5);

  // Priorities
  readonly priorities = signal<PriorityItem[]>([]);
  readonly interviews = signal<Interview[]>([]);

  // Health metrics
  readonly healthMetrics = signal<HealthMetric[]>([]);

  // Progress summary
  readonly totalApplications = signal(0);
  readonly interviewCount = signal(0);
  readonly offerCount = signal(0);
  readonly rejectedCount = signal(0);

  // Recent activity
  readonly recentActivity = signal<any[]>([]);

  ngOnInit(): void {
    this.loadDashboardData();
  }

  loadDashboardData(): void {
    this.isLoading.set(true);
    this.appService.listApplications({ limit: 50 }).subscribe({
      next: (res) => {
        this.processDashboardData(res.items);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.detail || 'Failed to load dashboard');
        this.isLoading.set(false);
      },
    });
  }

  processDashboardData(applications: ApplicationResponse[]): void {
    // Calculate progress summary
    this.totalApplications.set(applications.length);
    this.interviewCount.set(applications.filter(app => app.status === 'interview' || app.status === 'hr_round').length);
    this.offerCount.set(applications.filter(app => app.status === 'offer').length);
    this.rejectedCount.set(applications.filter(app => app.status === 'rejected').length);

    // Check if user has no applications (new user)
    const isNewUser = applications.length === 0;

    if (isNewUser) {
      // Show onboarding completion message instead of priorities
      const onboardingData = localStorage.getItem('ascendra_onboarding_data');
      let welcomeMessage = 'Start your job search journey';
      
      if (onboardingData) {
        const data = JSON.parse(onboardingData);
        welcomeMessage = `Looking for ${data.targetRole} roles`;
      }

      this.priorities.set([
        {
          type: 'apply',
          title: 'Add your first application',
          description: welcomeMessage,
          urgency: 'high',
        },
      ]);

      // Clear mock data for new users
      this.healthMetrics.set([]);
      this.interviews.set([]);
      this.recentActivity.set([]);
      return;
    }

    // Generate priorities (TODO: Replace with backend API)
    const priorities: PriorityItem[] = [];
    
    // Find applications needing follow-up (7+ days since applied)
    const followUpApps = applications.filter(app => {
      if (!app.applied_at) return false;
      const appliedDate = new Date(app.applied_at);
      const daysSinceApplied = Math.floor((Date.now() - appliedDate.getTime()) / (1000 * 60 * 60 * 24));
      return daysSinceApplied >= 7 && daysSinceApplied <= 14 && app.status === 'applied';
    });

    followUpApps.slice(0, 3).forEach(app => {
      const daysSinceApplied = Math.floor((Date.now() - new Date(app.applied_at!).getTime()) / (1000 * 60 * 60 * 24));
      priorities.push({
        type: 'follow-up',
        title: `Follow up with ${app.company}`,
        description: `Applied ${daysSinceApplied} days ago`,
        urgency: daysSinceApplied >= 10 ? 'high' : 'medium',
        application: app,
      });
    });

    // Add apply priority (TODO: Calculate from weekly goal)
    priorities.push({
      type: 'apply',
      title: 'Apply to 3 more roles',
      description: 'Weekly goal: 2/10 applications',
      urgency: 'medium',
    });

    this.priorities.set(priorities);

    // Generate health metrics (TODO: Replace with backend API)
    this.healthMetrics.set([
      {
        label: 'Response Rate',
        value: '18%',
        trend: 3,
        trendDirection: 'up',
      },
      {
        label: 'Interview Conv',
        value: '17%',
        trend: -2,
        trendDirection: 'down',
      },
      {
        label: 'Weekly Apps',
        value: '12',
        trend: 0,
        trendDirection: 'neutral',
      },
    ]);

    // Generate mock interviews (TODO: Replace with backend API)
    this.interviews.set([
      {
        id: '1',
        company: 'Google',
        role: 'Senior Frontend Engineer',
        date: 'Tomorrow',
        time: '2:00 PM',
        type: 'Technical Interview',
        applicationId: 'mock-1',
      },
    ]);

    // Generate recent activity from applications
    const activity = applications.slice(0, 5).map(app => ({
      type: 'application',
      title: `Applied to ${app.company}`,
      description: app.title,
      time: this.formatTimeAgo(app.created_at),
    }));
    this.recentActivity.set(activity);
  }

  formatTimeAgo(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
    return date.toLocaleDateString();
  }

  getTrendIcon(direction: 'up' | 'down' | 'neutral'): string {
    switch (direction) {
      case 'up': return '↑';
      case 'down': return '↓';
      case 'neutral': return '→';
    }
  }

  getTrendClass(direction: 'up' | 'down' | 'neutral'): string {
    switch (direction) {
      case 'up': return 'text-success';
      case 'down': return 'text-error';
      case 'neutral': return 'text-neutral';
    }
  }

  getUrgencyClass(urgency: 'high' | 'medium' | 'low'): string {
    switch (urgency) {
      case 'high': return 'badge-error';
      case 'medium': return 'badge-warning';
      case 'low': return 'badge-success';
    }
  }

  getPriorityIcon(type: 'follow-up' | 'apply' | 'update'): string {
    switch (type) {
      case 'follow-up': return '📧';
      case 'apply': return '📝';
      case 'update': return '📄';
    }
  }

  abs(value: number): number {
    return Math.abs(value);
  }
}
