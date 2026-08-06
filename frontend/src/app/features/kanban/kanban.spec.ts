import { ApplicationResponse } from '../../core/services/application.service';
import { deriveActivityEvents } from './kanban';

describe('deriveActivityEvents', () => {
  it('creates demo activity events for the seeded demo account', () => {
    const applications: ApplicationResponse[] = [
      {
        id: 'app-1',
        user_id: 'user-1',
        company: 'Google',
        title: 'Frontend Engineer',
        status: 'offer',
        priority: 'high',
        source: 'Referral',
        url: null,
        salary_range: null,
        notes: null,
        resume_id: 'resume-1',
        applied_at: '2026-07-23T09:00:00.000Z',
        created_at: '2026-07-23T09:00:00.000Z',
        updated_at: '2026-08-02T12:00:00.000Z',
        tags: [],
      },
    ];

    const events = deriveActivityEvents(applications, 'miya@gmail.com');

    expect(events.length).toBeGreaterThan(0);
    expect(events.some((event) => event.title.includes('Offer'))).toBeTrue();
    expect(events.some((event) => event.title.includes('Applied'))).toBeTrue();
  });
});
