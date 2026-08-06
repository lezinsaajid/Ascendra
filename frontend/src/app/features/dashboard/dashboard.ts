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
  readonly healthScore = signal(0);
  readonly healthScoreTrend = signal(0);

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

    // Calculate health score dynamically
    const healthScore = this.calculateHealthScore(applications);
    this.healthScore.set(healthScore.score);
    this.healthScoreTrend.set(healthScore.trend);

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

      // Clear data for new users
      this.healthMetrics.set([]);
      this.interviews.set([]);
      this.recentActivity.set([]);
      return;
    }

    // Generate priorities from real data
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

    // Calculate weekly applications
    const oneWeekAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
    const weeklyApps = applications.filter(app => new Date(app.created_at) >= oneWeekAgo);
    const weeklyGoal = 10;
    const remainingApps = Math.max(0, weeklyGoal - weeklyApps.length);

    if (remainingApps > 0) {
      priorities.push({
        type: 'apply',
        title: `Apply to ${remainingApps} more role${remainingApps > 1 ? 's' : ''}`,
        description: `Weekly goal: ${weeklyApps.length}/${weeklyGoal} applications`,
        urgency: remainingApps > 5 ? 'high' : 'medium',
      });
    }

    // Add assessment priority for applications in assessment stage
    const assessmentApps = applications.filter(app => app.status === 'assessment');
    assessmentApps.slice(0, 2).forEach(app => {
      priorities.push({
        type: 'update',
        title: `Complete ${app.company} assessment`,
        description: app.title,
        urgency: 'high',
        application: app,
      });
    });

    this.priorities.set(priorities);

    // Calculate health metrics from real data
    const metrics = this.calculateHealthMetrics(applications);
    this.healthMetrics.set(metrics);

    // Generate interviews from applications in interview stage
    const interviewApps = applications.filter(app => app.status === 'interview' || app.status === 'hr_round');
    const interviews: Interview[] = interviewApps.slice(0, 5).map(app => ({
      id: app.id,
      company: app.company,
      role: app.title,
      date: this.formatInterviewDate(app.updated_at),
      time: 'Scheduled',
      type: app.status === 'hr_round' ? 'HR Round' : 'Technical Interview',
      applicationId: app.id,
    }));
    this.interviews.set(interviews);

    // Generate recent activity from applications
    const activity = applications.slice(0, 5).map(app => ({
      type: 'application',
      title: `${this.getActivityTitle(app.status)} ${app.company}`,
      description: app.title,
      time: this.formatTimeAgo(app.created_at),
    }));
    this.recentActivity.set(activity);
  }

  calculateHealthScore(applications: ApplicationResponse[]): { score: number; trend: number } {
    let score = 0;
    
    // +20 if user applied to 10+ jobs this week
    const oneWeekAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
    const weeklyApps = applications.filter(app => new Date(app.created_at) >= oneWeekAgo);
    if (weeklyApps.length >= 10) score += 20;
    else if (weeklyApps.length >= 5) score += 10;

    // +20 if response rate >15%
    const movedPastApplied = applications.filter(app => 
      app.status !== 'wishlist' && app.status !== 'applied'
    ).length;
    const responseRate = applications.length > 0 ? (movedPastApplied / applications.length) * 100 : 0;
    if (responseRate > 15) score += 20;
    else if (responseRate > 10) score += 10;

    // +20 if interview rate >10%
    const interviewApps = applications.filter(app => 
      app.status === 'interview' || app.status === 'hr_round' || app.status === 'offer'
    ).length;
    const interviewRate = applications.length > 0 ? (interviewApps / applications.length) * 100 : 0;
    if (interviewRate > 10) score += 20;
    else if (interviewRate > 5) score += 10;

    // +20 if no inactivity for more than 7 days
    const latestApp = applications.sort((a, b) => 
      new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    )[0];
    if (latestApp) {
      const daysSinceLastActivity = Math.floor(
        (Date.now() - new Date(latestApp.created_at).getTime()) / (1000 * 60 * 60 * 24)
      );
      if (daysSinceLastActivity <= 7) score += 20;
      else if (daysSinceLastActivity <= 14) score += 10;
    }

    // +20 if has offers
    const hasOffers = applications.some(app => app.status === 'offer');
    if (hasOffers) score += 20;

    return { score: Math.min(100, score), trend: 5 };
  }

  calculateHealthMetrics(applications: ApplicationResponse[]): HealthMetric[] {
    const metrics: HealthMetric[] = [];
    
    // Response Rate
    const movedPastApplied = applications.filter(app => 
      app.status !== 'wishlist' && app.status !== 'applied'
    ).length;
    const responseRate = applications.length > 0 ? Math.round((movedPastApplied / applications.length) * 100) : 0;
    metrics.push({
      label: 'Response Rate',
      value: `${responseRate}%`,
      trend: responseRate > 15 ? 5 : responseRate > 10 ? 2 : -3,
      trendDirection: responseRate > 15 ? 'up' : responseRate > 10 ? 'up' : 'down',
    });

    // Interview Rate
    const interviewApps = applications.filter(app => 
      app.status === 'interview' || app.status === 'hr_round' || app.status === 'offer'
    ).length;
    const interviewRate = applications.length > 0 ? Math.round((interviewApps / applications.length) * 100) : 0;
    metrics.push({
      label: 'Interview Conv',
      value: `${interviewRate}%`,
      trend: interviewRate > 10 ? 5 : interviewRate > 5 ? 2 : -2,
      trendDirection: interviewRate > 10 ? 'up' : interviewRate > 5 ? 'neutral' : 'down',
    });

    // Weekly Apps
    const oneWeekAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
    const weeklyApps = applications.filter(app => new Date(app.created_at) >= oneWeekAgo).length;
    metrics.push({
      label: 'Weekly Apps',
      value: weeklyApps.toString(),
      trend: weeklyApps >= 10 ? 5 : weeklyApps >= 5 ? 2 : 0,
      trendDirection: weeklyApps >= 10 ? 'up' : weeklyApps >= 5 ? 'neutral' : 'neutral',
    });

    return metrics;
  }

  formatInterviewDate(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const days = Math.floor((date.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));
    
    if (days === 0) return 'Today';
    if (days === 1) return 'Tomorrow';
    if (days < 7) return `${days} days`;
    return date.toLocaleDateString();
  }

  getActivityTitle(status: string): string {
    const titles: Record<string, string> = {
      wishlist: 'Saved',
      applied: 'Applied to',
      assessment: 'Assessment for',
      interview: 'Interview with',
      hr_round: 'HR Round at',
      offer: 'Offer from',
      rejected: 'Rejected by',
    };
    return titles[status] || 'Updated';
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
