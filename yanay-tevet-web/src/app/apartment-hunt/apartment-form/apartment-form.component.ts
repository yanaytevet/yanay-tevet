import {Component, computed, inject, signal} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';
import {FormControl, FormGroup, ReactiveFormsModule} from '@angular/forms';
import {ActivatedRoute, RouterLink} from '@angular/router';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherArrowLeft, featherPlus, featherTrash2, featherUpload, featherX} from '@ng-icons/feather-icons';
import {
  ApartmentImageSchema,
  ApartmentSchema,
  ContactMethod,
  createApartmentView,
  deleteApartmentImageView,
  getApartmentView,
  ApartmentStatus,
  updateApartmentView,
  uploadApartmentImageView,
} from '../../../generated-files/api/apartment-hunt';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {FilesUploadService} from '../../common/services/files-upload.service';
import {RoutingService} from '../../shared/services/routing.service';
import {PageHeaderComponent} from '../../common/components/page/page-header/page-header.component';
import {LoadingStateComponent} from '../../common/components/page/loading-state/loading-state.component';
import {ErrorStateComponent} from '../../common/components/page/error-state/error-state.component';
import {CONTACT_METHOD_ORDER, LIKED_LEVELS, APARTMENT_STATUS_ORDER} from '../apartment-hunt.constants';
import {fill, injectStrings} from '../../shared/i18n/strings';
import {APARTMENT_HUNT_STRINGS} from '../i18n';

type ContactGroup = FormGroup<{
  method: FormControl<ContactMethod>;
  value: FormControl<string>;
  label: FormControl<string>;
}>;

@Component({
  selector: 'app-apartment-hunt-apartment-form',
  standalone: true,
  imports: [ReactiveFormsModule, NgIcon, RouterLink, PageHeaderComponent, LoadingStateComponent, ErrorStateComponent],
  providers: [provideIcons({featherArrowLeft, featherPlus, featherTrash2, featherUpload, featherX})],
  templateUrl: './apartment-form.component.html',
})
export class ApartmentFormComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly routingService = inject(RoutingService);
  private readonly dialogService = inject(DialogService);
  private readonly filesUploadService = inject(FilesUploadService);
  protected readonly t = injectStrings(APARTMENT_HUNT_STRINGS);

  readonly projectId = signal<number>(0);
  readonly apartmentId = signal<number | null>(null);
  readonly backUrl = computed(() => this.routingService.getApartmentHuntProjectUrl(this.projectId()));
  readonly isEditMode = computed(() => this.apartmentId() !== null);
  readonly isLoading = signal<boolean>(false);
  readonly isSaving = signal<boolean>(false);
  readonly isUploading = signal<boolean>(false);
  readonly loadError = signal<boolean>(false);
  readonly images = signal<ApartmentImageSchema[]>([]);

  readonly form = new FormGroup({
    title: new FormControl<string>('', {nonNullable: true}),
    status: new FormControl<ApartmentStatus>('saw', {nonNullable: true}),
    town: new FormControl<string>('', {nonNullable: true}),
    full_address: new FormControl<string>('', {nonNullable: true}),
    monthly_rent: new FormControl<number | null>(null),
    via_agency: new FormControl<boolean>(false, {nonNullable: true}),
    agency_fee: new FormControl<number | null>(null),
    monthly_tax_benefit: new FormControl<number | null>(null),
    has_protected_room: new FormControl<boolean>(false, {nonNullable: true}),
    liked_level: new FormControl<number | null>(null),
    rooms: new FormControl<number | null>(null),
    floor: new FormControl<number | null>(null),
    size_sqm: new FormControl<number | null>(null),
    available_from: new FormControl<string | null>(null),
    listing_url: new FormControl<string>('', {nonNullable: true}),
    notes: new FormControl<string>('', {nonNullable: true}),
  });

  readonly contacts = signal<ContactGroup[]>([]);

  private readonly formValue = toSignal(this.form.valueChanges, {initialValue: this.form.getRawValue()});
  readonly canSave = computed(() => {
    const value = this.formValue();
    const hasIdentity = !!value.title?.trim() || !!value.full_address?.trim();
    return hasIdentity && !this.isSaving() && !this.isLoading();
  });

  readonly statusOptions = APARTMENT_STATUS_ORDER;
  readonly contactMethodOptions = CONTACT_METHOD_ORDER;
  readonly likedLevels = LIKED_LEVELS;
  readonly likedLabels = computed<Record<number, string>>(() =>
    Object.fromEntries(LIKED_LEVELS.map(level => [level, fill(this.t().apartmentForm.likedValue, {level})])));

  protected readonly featherArrowLeft = featherArrowLeft;
  protected readonly featherPlus = featherPlus;
  protected readonly featherTrash2 = featherTrash2;
  protected readonly featherUpload = featherUpload;
  protected readonly featherX = featherX;

  constructor() {
    this.route.paramMap.subscribe(params => {
      this.projectId.set(Number(params.get('projectId')));
      const idStr = params.get('id');
      if (idStr) {
        const id = Number(idStr);
        this.apartmentId.set(id);
        void this.loadApartment(id);
      } else {
        this.apartmentId.set(null);
        this.contacts.set([this.buildContactGroup()]);
      }
    });
  }

  private buildContactGroup(method: ContactMethod = 'whatsapp', value = '', label = ''): ContactGroup {
    return new FormGroup({
      method: new FormControl<ContactMethod>(method, {nonNullable: true}),
      value: new FormControl<string>(value, {nonNullable: true}),
      label: new FormControl<string>(label, {nonNullable: true}),
    });
  }

  private async loadApartment(id: number): Promise<void> {
    this.isLoading.set(true);
    this.loadError.set(false);
    try {
      const res = await getApartmentView({path: {object_id: id}});
      const p = res.data;
      this.form.patchValue({
        title: p.title,
        status: p.status,
        town: p.town,
        full_address: p.full_address,
        monthly_rent: p.monthly_rent,
        via_agency: p.via_agency,
        agency_fee: p.agency_fee,
        monthly_tax_benefit: p.monthly_tax_benefit,
        has_protected_room: p.has_protected_room,
        liked_level: p.liked_level,
        rooms: p.rooms,
        floor: p.floor,
        size_sqm: p.size_sqm,
        available_from: p.available_from,
        listing_url: p.listing_url,
        notes: p.notes,
      });
      this.contacts.set(p.contacts.map(c => this.buildContactGroup(c.method, c.value, c.label)));
      this.images.set(p.images);
    } catch {
      this.loadError.set(true);
    } finally {
      this.isLoading.set(false);
    }
  }

  addContact(): void {
    this.contacts.update(prev => [...prev, this.buildContactGroup()]);
  }

  removeContact(group: ContactGroup): void {
    this.contacts.update(prev => prev.filter(g => g !== group));
  }

  private collectContacts() {
    return this.contacts()
      .map(g => g.getRawValue())
      .filter(c => c.value.trim() !== '');
  }

  async onSave(): Promise<void> {
    if (!this.canSave()) {
      return;
    }
    this.isSaving.set(true);
    try {
      const raw = this.form.getRawValue();
      const writable = {
        ...raw,
        available_from: raw.available_from || null,
      };
      const contacts = this.collectContacts();
      const id = this.apartmentId();
      if (id !== null) {
        await updateApartmentView({body: {...writable, contacts}, path: {object_id: id}});
      } else {
        await createApartmentView({body: {...writable, project_id: this.projectId(), contacts}});
      }
      await this.routingService.navigateToApartmentHuntProject(this.projectId());
    } catch (err) {
      const t = this.t();
      await this.dialogService.showNotificationDialog({title: t.common.error, text: fill(t.apartmentForm.saveFailed, {error: `${err}`})});
    } finally {
      this.isSaving.set(false);
    }
  }

  async onCancel(): Promise<void> {
    await this.routingService.navigateToApartmentHuntProject(this.projectId());
  }

  async uploadImage(): Promise<void> {
    const id = this.apartmentId();
    if (id === null) {
      return;
    }
    try {
      const updated = await this.filesUploadService.uploadFile<ApartmentSchema>(
        'image/*',
        async (files: File[]) => {
          this.isUploading.set(true);
          const res = await uploadApartmentImageView({body: {files}, path: {object_id: id}});
          return res.data;
        },
      );
      this.images.set(updated.images);
    } catch (err) {
      const t = this.t();
      await this.dialogService.showNotificationDialog({title: t.common.error, text: fill(t.apartmentForm.uploadFailed, {error: `${err}`})});
    } finally {
      this.isUploading.set(false);
    }
  }

  async deleteImage(image: ApartmentImageSchema): Promise<void> {
    try {
      await deleteApartmentImageView({path: {object_id: image.id}});
      this.images.update(prev => prev.filter(i => i.id !== image.id));
    } catch (err) {
      const t = this.t();
      await this.dialogService.showNotificationDialog({title: t.common.error, text: fill(t.apartmentForm.deletePhotoFailed, {error: `${err}`})});
    }
  }
}
