// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
import { Component, inject, input } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-login',
  imports: [FormsModule],
  template: `
    <form (ngSubmit)="login()">
      <input name="email" [(ngModel)]="email" />
      <input name="password" type="password" [(ngModel)]="password" />
      <button type="submit">Sign in</button>
    </form>
  `,
})
export class LoginComponent {
  private readonly http = inject(HttpClient);
  readonly returnUrl = input<string>('/');
  email = '';
  password = '';

  login(): void {
    this.http.post<any>('/api/login', { email: this.email, password: this.password }).subscribe((res) => {
      localStorage.setItem('access_token', res.accessToken);
      localStorage.setItem('refresh_token', res.refreshToken);
      localStorage.setItem('role', res.role);
      window.location.href = this.returnUrl();
    });
  }
}
