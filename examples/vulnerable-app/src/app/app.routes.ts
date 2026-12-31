// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
import { CanActivateFn, Routes } from '@angular/router';

export const adminGuard: CanActivateFn = () => localStorage.getItem('role') === 'admin';

export const routes: Routes = [
  { path: 'login', loadComponent: () => import('./login.component').then((m) => m.LoginComponent) },
  { path: 'profile/:id', loadComponent: () => import('./profile.component').then((m) => m.ProfileComponent) },
  { path: 'widgets', loadComponent: () => import('./widget.component').then((m) => m.WidgetComponent) },
  {
    path: 'admin',
    canActivate: [adminGuard],
    loadComponent: () => import('./profile.component').then((m) => m.AdminUsersComponent),
  },
];
