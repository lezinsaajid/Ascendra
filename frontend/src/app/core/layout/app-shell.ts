import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-shell',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './app-shell.html',
  styleUrl: './app-shell.scss',
})
export class AppShell {
  readonly navItems = [
    { label: 'Kanban', path: '/kanban' },
    { label: 'Applications', path: '/applications' },
    { label: 'Insights', path: '/insights' },
    { label: 'Resumes', path: '/resumes' },
  ];
}
