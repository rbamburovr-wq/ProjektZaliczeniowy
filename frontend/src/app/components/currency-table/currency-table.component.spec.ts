import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CurrencyTableComponent } from './currency-table.component';
import { GroupedRate } from '../../models/currency.model';

describe('CurrencyTableComponent', () => {
  let fixture: ComponentFixture<CurrencyTableComponent>;
  let component: CurrencyTableComponent;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CurrencyTableComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(CurrencyTableComponent);
    component = fixture.componentInstance;
  });

  it('shows empty message when no rows', () => {
    fixture.componentRef.setInput('rows', []);
    fixture.detectChanges();
    const text = (fixture.nativeElement as HTMLElement).textContent || '';
    expect(text).toContain('Brak danych');
  });

  it('renders a row per grouped rate', () => {
    const rows: GroupedRate[] = [
      {
        code: 'USD', name: 'dolar', period: '2024-01',
        average_rate: '4.0000', min_rate: '3.9000', max_rate: '4.1000',
        samples: 2,
      },
      {
        code: 'EUR', name: 'euro', period: '2024-01',
        average_rate: '4.3000', min_rate: '4.3000', max_rate: '4.3000',
        samples: 1,
      },
    ];
    fixture.componentRef.setInput('rows', rows);
    fixture.componentRef.setInput('period', 'month');
    fixture.detectChanges();

    const trs = (fixture.nativeElement as HTMLElement).querySelectorAll('tbody tr');
    expect(trs.length).toBe(2);
    expect((trs[0] as HTMLElement).textContent).toContain('USD');
    expect((trs[1] as HTMLElement).textContent).toContain('EUR');
  });

  it('hasRows computed reflects the input', () => {
    fixture.componentRef.setInput('rows', []);
    expect(component.hasRows()).toBeFalse();
    fixture.componentRef.setInput('rows', [
      {
        code: 'USD', name: 'd', period: '2024',
        average_rate: '1', min_rate: '1', max_rate: '1', samples: 1,
      },
    ] as GroupedRate[]);
    expect(component.hasRows()).toBeTrue();
  });
});
