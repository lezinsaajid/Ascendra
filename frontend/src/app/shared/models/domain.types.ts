/** Application pipeline status (Kanban columns). */
export enum ApplicationStatus {
  Wishlist = 'WISHLIST',
  Applied = 'APPLIED',
  Assessment = 'ASSESSMENT',
  Interview = 'INTERVIEW',
  HrRound = 'HR_ROUND',
  Offer = 'OFFER',
  Rejected = 'REJECTED',
}

/** Where the job posting was found. */
export enum JobSource {
  LinkedIn = 'LINKEDIN',
  Indeed = 'INDEED',
  Glassdoor = 'GLASSDOOR',
  CompanyWebsite = 'COMPANY_WEBSITE',
  Referral = 'REFERRAL',
  Recruiter = 'RECRUITER',
  Other = 'OTHER',
}

/** User-assigned priority for triage. */
export enum Priority {
  High = 'HIGH',
  Medium = 'MEDIUM',
  Low = 'LOW',
}

/** Shared vocabulary for filtering and grouping. */
export interface Tag {
  id: string;
  name: string;
}
