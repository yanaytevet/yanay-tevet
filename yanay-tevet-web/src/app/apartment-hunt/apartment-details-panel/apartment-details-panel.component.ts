import {Component, computed, inject, input} from '@angular/core';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {bootstrapStar, bootstrapStarFill} from '@ng-icons/bootstrap-icons';
import {ApartmentSchema, Currency} from '../../../generated-files/api/apartment-hunt';
import {LIKED_LEVELS, moneyFormat, parseDate} from '../apartment-hunt.constants';
import {fill, injectStrings} from '../../shared/i18n/strings';
import {LanguageService} from '../../shared/i18n/language.service';
import {APARTMENT_HUNT_STRINGS} from '../i18n';

@Component({
  selector: 'app-apartment-details-panel',
  standalone: true,
  imports: [NgIcon],
  providers: [provideIcons({bootstrapStar, bootstrapStarFill})],
  templateUrl: './apartment-details-panel.component.html',
})
export class ApartmentDetailsPanelComponent {
  private readonly languageService = inject(LanguageService);
  protected readonly t = injectStrings(APARTMENT_HUNT_STRINGS);

  readonly apartment = input.required<ApartmentSchema>();
  readonly currency = input.required<Currency>();

  readonly starLevels = LIKED_LEVELS;

  readonly roomsFloorSize = computed<string>(() => {
    const apartment = this.apartment();
    const number = (value: number | null) => (value === null ? '—' : value.toLocaleString(this.languageService.language()));
    return fill(this.t().panel.roomsFloorSizeValue, {
      rooms: number(apartment.rooms),
      floor: number(apartment.floor),
      size: number(apartment.size_sqm),
    });
  });

  readonly taxBenefit = computed<string>(() => {
    const amount = this.apartment().monthly_tax_benefit;
    return amount === null ? '—' : moneyFormat(this.languageService.language(), this.currency()).format(amount);
  });

  readonly agency = computed<string>(() => {
    const apartment = this.apartment();
    const t = this.t().panel;
    const parts = [apartment.via_agency ? t.viaAgency : t.noAgency];
    if (apartment.agency_fee !== null) {
      const amount = moneyFormat(this.languageService.language(), this.currency()).format(apartment.agency_fee);
      parts.push(fill(t.agencyFee, {amount}));
    }
    return parts.join(' · ');
  });

  readonly availableFrom = computed<string>(() => {
    const date = this.apartment().available_from;
    return date ? new Intl.DateTimeFormat(this.languageService.language(), {dateStyle: 'medium'}).format(parseDate(date)) : '—';
  });

  readonly contactMethodLabels = computed<Record<number, string>>(() => {
    const t = this.t();
    return Object.fromEntries(this.apartment().contacts.map(c => [c.id, fill(t.panel.contactMethod, {method: t.contactMethods[c.method]})]));
  });

  protected readonly bootstrapStar = bootstrapStar;
  protected readonly bootstrapStarFill = bootstrapStarFill;
}
