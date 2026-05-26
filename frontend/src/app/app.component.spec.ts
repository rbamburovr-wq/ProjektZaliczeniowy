import { ComponentFixture, TestBed } from '@angular/core/testing';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';

import { AppComponent } from './app.component';
import { environment } from '../environments/environment';

describe('AppComponent', () => {
  let fixture: ComponentFixture<AppComponent>;
  let component: AppComponent;
  let httpMock: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AppComponent],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();

    fixture = TestBed.createComponent(AppComponent);
    component = fixture.componentInstance;
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => httpMock.verify());

  function flushInit(): void {
    fixture.detectChanges(); // triggers ngOnInit
    httpMock
      .expectOne(`${environment.apiBaseUrl}/currencies/`)
      .flush([{ code: 'USD', name: 'dolar' }]);
    httpMock
      .expectOne(
        (r) =>
          r.url === `${environment.apiBaseUrl}/currencies/grouped/` &&
          r.params.get('period') === 'month',
      )
      .flush([]);
  }

  it('creates and loads initial data', () => {
    flushInit();
    expect(component).toBeTruthy();
    expect(component.currencies().length).toBe(1);
  });

  it('clicking the fetch button POSTs to /currencies/fetch/', () => {
    flushInit();

    const btn: HTMLButtonElement = fixture.nativeElement.querySelector(
      '[data-testid="fetch-button"]',
    );
    btn.click();

    const fetchReq = httpMock.expectOne(
      `${environment.apiBaseUrl}/currencies/fetch/`,
    );
    expect(fetchReq.request.method).toBe('POST');
    fetchReq.flush({
      fetched: 3, created: 3, updated: 0,
      start_date: component.startDate(), end_date: component.endDate(),
    });

    // After fetch the component refreshes the two lists.
    httpMock
      .expectOne(`${environment.apiBaseUrl}/currencies/`)
      .flush([{ code: 'USD', name: 'dolar' }]);
    httpMock
      .expectOne((r) => r.url === `${environment.apiBaseUrl}/currencies/grouped/`)
      .flush([]);

    fixture.detectChanges();
    const msg: HTMLElement = fixture.nativeElement.querySelector(
      '[data-testid="fetch-message"]',
    );
    expect(msg.textContent).toContain('Pobrano 3');
  });

  it('changing the period re-queries grouped rates', () => {
    flushInit();

    component.onPeriodChange('year');
    const req = httpMock.expectOne(
      (r) =>
        r.url === `${environment.apiBaseUrl}/currencies/grouped/` &&
        r.params.get('period') === 'year',
    );
    req.flush([
      {
        code: 'USD', name: 'dolar', period: '2024',
        average_rate: '4.0000', min_rate: '3.9000', max_rate: '4.1000',
        samples: 250,
      },
    ]);
    expect(component.rows().length).toBe(1);
  });

  it('shows error message when fetch fails', () => {
    flushInit();
    component.fetchFromNbp();
    httpMock
      .expectOne(`${environment.apiBaseUrl}/currencies/fetch/`)
      .flush({ detail: 'NBP unavailable' }, { status: 502, statusText: 'Bad Gateway' });

    fixture.detectChanges();
    expect(component.error()).toBe('NBP unavailable');
  });
});
