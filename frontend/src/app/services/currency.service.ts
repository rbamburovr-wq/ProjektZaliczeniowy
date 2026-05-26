import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import {
  Currency,
  ExchangeRate,
  FetchResult,
  GroupedRate,
  Period,
} from '../models/currency.model';

@Injectable({ providedIn: 'root' })
export class CurrencyService {
  private readonly http = inject(HttpClient);
  private readonly base = environment.apiBaseUrl;

  listCurrencies(): Observable<Currency[]> {
    return this.http.get<Currency[]>(`${this.base}/currencies/`);
  }

  ratesForDate(date: string): Observable<ExchangeRate[]> {
    return this.http.get<ExchangeRate[]>(`${this.base}/currencies/${date}/`);
  }

  fetchFromNbp(startDate?: string, endDate?: string): Observable<FetchResult> {
    const body: Record<string, string> = {};
    if (startDate) body['start_date'] = startDate;
    if (endDate) body['end_date'] = endDate;
    return this.http.post<FetchResult>(`${this.base}/currencies/fetch/`, body);
  }

  groupedRates(period: Period, code?: string): Observable<GroupedRate[]> {
    let params = new HttpParams().set('period', period);
    if (code) params = params.set('code', code);
    return this.http.get<GroupedRate[]>(
      `${this.base}/currencies/grouped/`,
      { params },
    );
  }
}
