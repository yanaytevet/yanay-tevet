import {Component, computed, inject, signal} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {ActivatedRoute, RouterLink} from '@angular/router';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherArrowLeft} from '@ng-icons/feather-icons';
import {
  createRentersProjectView,
  Currency,
  getHousingProjectView,
  updateHousingProjectView,
} from '../../../generated-files/api/renters-crm';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {RoutingService} from '../../shared/services/routing.service';
import {PageHeaderComponent} from '../../common/components/page/page-header/page-header.component';
import {LoadingStateComponent} from '../../common/components/page/loading-state/loading-state.component';
import {ErrorStateComponent} from '../../common/components/page/error-state/error-state.component';
import {CURRENCY_ORDER} from '../renters-crm.constants';
import {fill, injectStrings} from '../../shared/i18n/strings';
import {RENTERS_CRM_STRINGS} from '../i18n';

@Component({
  selector: 'app-renters-project-form',
  standalone: true,
  imports: [ReactiveFormsModule, NgIcon, RouterLink, PageHeaderComponent, LoadingStateComponent, ErrorStateComponent],
  providers: [provideIcons({featherArrowLeft})],
  templateUrl: './project-form.component.html',
})
export class RentersProjectFormComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly routingService = inject(RoutingService);
  private readonly dialogService = inject(DialogService);
  protected readonly t = injectStrings(RENTERS_CRM_STRINGS);

  readonly projectId = signal<number | null>(null);
  readonly backUrl = computed(() => {
    const id = this.projectId();
    return id !== null ? this.routingService.getRentersCrmProjectUrl(id) : this.routingService.getRentersCrmUrl();
  });
  readonly isEditMode = computed(() => this.projectId() !== null);
  readonly isLoading = signal<boolean>(false);
  readonly isSaving = signal<boolean>(false);
  readonly loadError = signal<boolean>(false);

  readonly nameCtrl = new FormControl<string>('', {nonNullable: true});
  readonly descriptionCtrl = new FormControl<string>('', {nonNullable: true});
  readonly currencyCtrl = new FormControl<Currency>('nis', {nonNullable: true});
  readonly initialAskedRentCtrl = new FormControl<number | null>(null);

  private readonly nameValue = toSignal(this.nameCtrl.valueChanges, {initialValue: ''});
  readonly canSave = computed(() => !!this.nameValue()?.trim() && !this.isSaving() && !this.isLoading());

  readonly currencyOptions = CURRENCY_ORDER;

  protected readonly featherArrowLeft = featherArrowLeft;

  constructor() {
    this.route.paramMap.subscribe(params => {
      const idStr = params.get('id');
      if (idStr) {
        const id = Number(idStr);
        this.projectId.set(id);
        void this.loadProject(id);
      } else {
        this.projectId.set(null);
      }
    });
  }

  private async loadProject(id: number): Promise<void> {
    this.isLoading.set(true);
    this.loadError.set(false);
    try {
      const res = await getHousingProjectView({path: {object_id: id}});
      this.nameCtrl.setValue(res.data.name);
      this.descriptionCtrl.setValue(res.data.description);
      this.currencyCtrl.setValue(res.data.currency);
      this.initialAskedRentCtrl.setValue(res.data.initial_asked_rent);
    } catch {
      this.loadError.set(true);
    } finally {
      this.isLoading.set(false);
    }
  }

  async onSave(): Promise<void> {
    const name = this.nameCtrl.value.trim();
    if (!name || this.isSaving()) {
      return;
    }
    this.isSaving.set(true);
    try {
      const body = {
        name,
        description: this.descriptionCtrl.value.trim(),
        currency: this.currencyCtrl.value,
        initial_asked_rent: this.initialAskedRentCtrl.value,
      };
      const id = this.projectId();
      if (id !== null) {
        await updateHousingProjectView({body, path: {object_id: id}});
        await this.routingService.navigateToRentersCrmProject(id);
      } else {
        const res = await createRentersProjectView({body});
        await this.routingService.navigateToRentersCrmProject(res.data.id);
      }
    } catch (err) {
      const t = this.t();
      await this.dialogService.showNotificationDialog({
        title: t.common.error,
        text: fill(t.projectForm.saveFailed, {error: `${err}`}),
      });
    } finally {
      this.isSaving.set(false);
    }
  }

  async onCancel(): Promise<void> {
    const id = this.projectId();
    if (id !== null) {
      await this.routingService.navigateToRentersCrmProject(id);
    } else {
      await this.routingService.navigateToRentersCrm();
    }
  }
}
