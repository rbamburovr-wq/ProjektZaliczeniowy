import { TestBed } from '@angular/core/testing';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';

import { CurrencyService } from './currency.service';
import { environment } from '../../environments/environment';

describe('CurrencyService', () => {
  let service: CurrencyService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        CurrencyService,
        provideHttpClient(),
        provideHttpClientTesting(),
      ],
    });
    service = TestBed.inject(CurrencyService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => httpMock.verify());

  it('GET /currencies/', () => {
    let result: any;
    service.listCurrencies().subscribe((rows) => (result = rows));

    const req = httpMock.expectOne(`${environment.apiBaseUrl}/currencies/`);
    expect(req.request.method).toBe('GET');
    req.flush([{ code: 'USD', name: 'dolar' }]);

    expect(result.length).toBe(1);
    expect(result[0].code).toBe('USD');
  });

  it('GET /currencies/<date>/', () => {
    service.ratesForDate('2024-01-02').subscribe();
    const req = httpMock.expectOne(
      `${environment.apiBaseUrl}/currencies/2024-01-02/`,
    );
    expect(req.request.method).toBe('GET');
    req.flush([]);
  });

  it('POST /currencies/fetch/ sends start_date and end_date', () => {
    service.fetchFromNbp('2024-01-01', '2024-01-10').subscribe();
    const req = httpMock.expectOne(
      `${environment.apiBaseUrl}/currencies/fetch/`,
    );
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({
      start_date: '2024-01-01',
      end_date: '2024-01-10',
    });
    req.flush({
      fetched: 0,
      created: 0,
      updated: 0,
      start_date: '2024-01-01',
      end_date: '2024-01-10',
    });
  });

  it('POST /currencies/fetch/ omits empty fields', () => {
    service.fetchFromNbp().subscribe();
    const req = httpMock.expectOne(
      `${environment.apiBaseUrl}/currencies/fetch/`,
    );
    expect(req.request.body).toEqual({});
    req.flush({
      fetched: 0,
      created: 0,
      updated: 0,
      start_date: '',
      end_date: '',
    });
  });

  it('GET /currencies/grouped/ with period and code', () => {
    service.groupedRates('month', 'USD').subscribe();
    const req = httpMock.expectOne(
      (r) =>
        r.url === `${environment.apiBaseUrl}/currencies/grouped/` &&
        r.params.get('period') === 'month' &&
        r.params.get('code') === 'USD',
    );
    expect(req.request.method).toBe('GET');
    req.flush([]);
  });
});
