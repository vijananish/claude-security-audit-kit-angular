// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
import { formatDate } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { AfterViewInit, Component, ElementRef, inject, input, viewChild } from '@angular/core';
import { DomSanitizer, SafeHtml, SafeResourceUrl } from '@angular/platform-browser';

@Component({
  selector: 'app-profile',
  template: `
    <h1>{{ displayName }}</h1>
    <section [innerHTML]="bio"></section>
    <p [innerHTML]="signature"></p>
    <div #banner></div>
    <iframe [src]="portfolio" title="portfolio"></iframe>
    <small>Member since {{ since }}</small>
  `,
})
export class ProfileComponent implements AfterViewInit {
  private readonly http = inject(HttpClient);
  private readonly sanitizer = inject(DomSanitizer);
  readonly id = input.required<string>();
  readonly msg = input<string>('');
  readonly fmt = input<string>('mediumDate');
  readonly banner = viewChild.required<ElementRef<HTMLDivElement>>('banner');
  displayName = '';
  bio: SafeHtml = '';
  signature = '';
  portfolio: SafeResourceUrl = '';
  since = '';

  ngAfterViewInit(): void {
    this.banner().nativeElement.innerHTML = `Welcome back! ${this.msg()}`;
    this.http.get<any>(`/api/users/${this.id()}`).subscribe((user) => {
      this.displayName = user.displayName;
      this.bio = this.sanitizer.bypassSecurityTrustHtml(user.bioHtml);
      this.signature = user.signatureHtml;
      this.portfolio = this.sanitizer.bypassSecurityTrustResourceUrl(user.portfolioUrl);
      this.since = formatDate(user.createdAt, this.fmt(), 'en-US');
    });
  }
}

@Component({
  selector: 'app-admin-users',
  template: `@for (u of users; track u.id) { <li>{{ u.email }} - {{ u.ssn }}</li> }`,
})
export class AdminUsersComponent {
  users: any[] = [];
  constructor() {
    inject(HttpClient).get<any[]>('/api/admin/users').subscribe((u) => (this.users = u));
  }
}
