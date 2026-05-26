import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { CurrencyService } from './services/currency.service';
import {
  Currency,
  FetchResult,
  GroupedRate,
  Period,
} from './models/currency.model';
import { CurrencyTableComponent } from './components/currency-table/currency-table.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, CurrencyTableComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css',
})
export class AppComponent {
  private readonly api = inject(CurrencyService);

  readonly today = new Date().toISOString().slice(0, 10);
  readonly defaultStart = (() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return d.toISOString().slice(0, 10);
  })();

  readonly startDate = signal(this.defaultStart);
  readonly endDate = signal(this.today);
  readonly period = signal<Period>('month');
  readonly selectedCode = signal<string>('');

  readonly currencies = signal<Currency[]>([]);
  readonly rows = signal<GroupedRate[]>([]);
  readonly loading = signal(false);
  readonly message = signal<string>('');
  readonly error = signal<string>('');

  readonly periods: Period[] = ['year', 'quarter', 'month', 'day'];

  ngOnInit(): void {
    this.refreshCurrencies();
    this.refreshGrouped();
  }

  fetchFromNbp(): void {
    this.loading.set(true);
    this.error.set('');
    this.message.set('');
    this.api.fetchFromNbp(this.startDate(), this.endDate()).subscribe({
      next: (result: FetchResult) => {
        this.message.set(
          `Pobrano ${result.fetched} kursów (nowe: ${result.created}, ` +
            `zaktualizowane: ${result.updated}) z zakresu ` +
            `${result.start_date} – ${result.end_date}.`,
        );
        this.refreshCurrencies();
        this.refreshGrouped();
      },
      error: (err) => {
        this.error.set(
          err?.error?.detail || 'Błąd pobierania danych z API NBP.',
        );
      },
      complete: () => this.loading.set(false),
    });
  }

  refreshCurrencies(): void {
    this.api.listCurrencies().subscribe({
      next: (list) => this.currencies.set(list),
      error: () => this.currencies.set([]),
    });
  }

  refreshGrouped(): void {
    this.api
      .groupedRates(this.period(), this.selectedCode() || undefined)
      .subscribe({
        next: (rows) => this.rows.set(rows),
        error: () => this.rows.set([]),
      });
  }

  onPeriodChange(p: Period): void {
    this.period.set(p);
    this.refreshGrouped();
  }

  onCodeChange(code: string): void {
    this.selectedCode.set(code);
    this.refreshGrouped();
  }
}
