// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
import '@angular/compiler';
import { Component, ViewContainerRef, inject, input, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Component({ selector: 'app-widgets', template: '' })
export class WidgetComponent implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly vcr = inject(ViewContainerRef);
  readonly owner = input<string>('');

  ngOnInit(): void {
    this.http.get<{ template: string }>(`/api/widgets?owner=${this.owner()}`).subscribe((w) => {
      const Dynamic = Component({ selector: 'app-user-widget', template: w.template })(class {});
      this.vcr.createComponent(Dynamic);
    });
  }
}
