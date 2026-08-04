import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router } from '@angular/router';
import { of } from 'rxjs';
import { ApplicationDetailsPage } from './application-details';
import { ApplicationService } from '../../core/services/application.service';
import { ResumeService } from '../../core/services/resume.service';

describe('ApplicationDetailsPage', () => {
  let component: ApplicationDetailsPage;
  let fixture: ComponentFixture<ApplicationDetailsPage>;
  let applicationService: jasmine.SpyObj<ApplicationService>;
  let resumeService: jasmine.SpyObj<ResumeService>;

  beforeEach(async () => {
    applicationService = jasmine.createSpyObj('ApplicationService', ['getApplication', 'updateApplication', 'deleteApplication']);
    resumeService = jasmine.createSpyObj('ResumeService', ['listResumes']);

    await TestBed.configureTestingModule({
      imports: [ApplicationDetailsPage],
      providers: [
        { provide: ApplicationService, useValue: applicationService },
        { provide: ResumeService, useValue: resumeService },
        {
          provide: ActivatedRoute,
          useValue: { snapshot: { paramMap: { get: () => 'app-1' } } },
        },
        {
          provide: Router,
          useValue: { navigate: jasmine.createSpy('navigate') },
        },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(ApplicationDetailsPage);
    component = fixture.componentInstance;
  });

  it('saves updated application details through the service', () => {
    const existingApplication = {
      id: 'app-1',
      user_id: 'user-1',
      company: 'Example Corp',
      title: 'Senior Frontend Engineer',
      status: 'applied',
      priority: 'medium',
      source: 'LinkedIn',
      url: null,
      salary_range: null,
      notes: 'Original notes',
      resume_id: null,
      applied_at: '2026-08-01T00:00:00Z',
      created_at: '2026-08-01T00:00:00Z',
      updated_at: '2026-08-01T00:00:00Z',
      tags: [],
    };

    const updatedApplication = { ...existingApplication, company: 'Acme Inc', title: 'Staff Engineer', status: 'interview', priority: 'high', source: 'Referral', notes: 'Updated notes' };

    applicationService.getApplication.and.returnValue(of(existingApplication as any));
    applicationService.updateApplication.and.returnValue(of(updatedApplication as any));
    resumeService.listResumes.and.returnValue(of([]));

    component.ngOnInit();
    component.editApplication();
    component.detailsForm.patchValue({
      company: 'Acme Inc',
      title: 'Staff Engineer',
      status: 'interview',
      priority: 'high',
      source: 'Referral',
      salary_range: '$180k',
      url: 'https://jobs.example.com/apply',
      notes: 'Updated notes',
    });

    component.saveApplication();

    expect(applicationService.updateApplication).toHaveBeenCalledWith('app-1', jasmine.objectContaining({
      company: 'Acme Inc',
      title: 'Staff Engineer',
      status: 'interview',
      priority: 'high',
      source: 'Referral',
      salary_range: '$180k',
      url: 'https://jobs.example.com/apply',
      notes: 'Updated notes',
    }));
    expect(component.application()?.company).toBe('Acme Inc');
    expect(component.isEditing()).toBeFalse();
  });
});
