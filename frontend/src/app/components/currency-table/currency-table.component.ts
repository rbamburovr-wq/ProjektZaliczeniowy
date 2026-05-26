import { Component, computed, input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { GroupedRate } from '../../models/currency.model';

@Component({
  selector: 'app-currency-table',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './currency-table.component.html',
  styleUrl: './currency-table.component.css',
})
export class CurrencyTableComponent {
  readonly rows = input<GroupedRate[]>([]);
  readonly period = input<string>('month');

  readonly hasRows = computed(() => this.rows().length > 0);
}
