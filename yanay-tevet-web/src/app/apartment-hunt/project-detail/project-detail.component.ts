import {Component, computed, inject, signal} from '@angular/core';
import {ActivatedRoute, RouterLink} from '@angular/router';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {
  featherArrowLeft,
  featherChevronRight,
  featherCheckCircle,
  featherEdit,
  featherMoreHorizontal,
  featherPlus,
  featherRotateCcw,
  featherShare2,
  featherTrash2,
} from '@ng-icons/feather-icons';
import {
  ApartmentSchema,
  deleteApartmentView,
  deleteHousingProjectView,
  finishHousingProjectView,
  getHousingProjectView,
  listProjectMembersView,
  paginateApartmentsView,
  ApartmentStatus,
  HousingProjectSchema,
  reopenHousingProjectView,
  shareHousingProjectView,
  unshareHousingProjectView,
  updateApartmentView,
} from '../../../generated-files/api/apartment-hunt';
import {AuthenticationService} from '../../common/authentication/authentication.service';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {RoutingService} from '../../shared/services/routing.service';
import {LIKED_OPTIONS, moneyFormat, parseDate, APARTMENT_STATUS_ORDER} from '../apartment-hunt.constants';
import {fill, injectStrings, plural} from '../../shared/i18n/strings';
import {LanguageService} from '../../shared/i18n/language.service';
import {APARTMENT_HUNT_STRINGS} from '../i18n';
import {ShareDialogComponent} from '../../common/dialogs/share-dialog/share-dialog.component';
import {MenuButtonComponent, MenuItem, SEPARATOR} from '../../common/components/menu-button/menu-button.component';
import {PageHeaderComponent} from '../../common/components/page/page-header/page-header.component';
import {EmptyStateComponent} from '../../common/components/page/empty-state/empty-state.component';
import {LoadingStateComponent} from '../../common/components/page/loading-state/loading-state.component';
import {ErrorStateComponent} from '../../common/components/page/error-state/error-state.component';
import {ApartmentDetailsPanelComponent} from '../apartment-details-panel/apartment-details-panel.component';

@Component({
  selector: 'app-apartment-hunt-project-detail',
  standalone: true,
  imports: [
    NgIcon, ApartmentDetailsPanelComponent, RouterLink, MenuButtonComponent,
    PageHeaderComponent, EmptyStateComponent, LoadingStateComponent, ErrorStateComponent,
  ],
  providers: [provideIcons({
    featherArrowLeft, featherChevronRight, featherCheckCircle, featherEdit, featherMoreHorizontal, featherPlus,
    featherRotateCcw, featherShare2, featherTrash2,
  })],
  templateUrl: './project-detail.component.html',
})
export class ProjectDetailComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly routingService = inject(RoutingService);

  readonly allProjectsUrl = this.routingService.getApartmentHuntUrl();
  private readonly dialogService = inject(DialogService);
  private readonly authService = inject(AuthenticationService);
  private readonly languageService = inject(LanguageService);
  protected readonly t = injectStrings(APARTMENT_HUNT_STRINGS);

  readonly projectId = signal<number | null>(null);
  readonly project = signal<HousingProjectSchema | null>(null);
  readonly apartments = signal<ApartmentSchema[]>([]);
  readonly isLoading = signal<boolean>(true);
  readonly loadError = signal<boolean>(false);
  readonly isUpdatingStatus = signal<boolean>(false);
  readonly expandedIds = signal<Set<number>>(new Set());
  readonly savingFieldId = signal<number | null>(null);

  readonly isOwner = computed(() => {
    const project = this.project();
    return !!project && project.owner_id === this.authService.user()?.id;
  });
  readonly isFinished = computed(() => this.project()?.status === 'finished');

  readonly expandedMap = computed(() => {
    const ids = this.expandedIds();
    return Object.fromEntries(this.apartments().map(p => [p.id, ids.has(p.id)]));
  });

  readonly headerSubtitle = computed(() => {
    const project = this.project();
    if (project === null) {
      return null;
    }
    const t = this.t();
    return [
      t.currencies[project.currency],
      fill(t.detail.owner, {name: project.owner_username}),
      plural(this.languageService.language(), project.member_count, t.common.members),
    ].join(' · ');
  });

  // Rent and last-update date per apartment, in the site language's format.
  readonly rentLabels = computed<Record<number, string | null>>(() => {
    const project = this.project();
    if (project === null) {
      return {};
    }
    const money = moneyFormat(this.languageService.language(), project.currency);
    return Object.fromEntries(this.apartments().map(p => [p.id, p.monthly_rent === null ? null : money.format(p.monthly_rent)]));
  });

  readonly updatedLabels = computed<Record<number, string>>(() => {
    const format = new Intl.DateTimeFormat(this.languageService.language(), {dateStyle: 'medium'});
    return Object.fromEntries(this.apartments().map(p => [p.id, format.format(parseDate(p.updated_at))]));
  });

  // Share and Edit sit in the header; finishing and deleting live behind "more".
  readonly overflowActions = computed<MenuItem[]>(() => {
    const t = this.t().detail;
    const actions: MenuItem[] = [
      {
        display: this.isFinished() ? t.reopen : t.finish,
        icon: this.isFinished() ? featherRotateCcw : featherCheckCircle,
        disabled: this.isUpdatingStatus(),
        callback: () => void this.toggleFinished(),
      },
    ];
    if (this.isOwner()) {
      actions.push(SEPARATOR);
      actions.push({display: t.deleteProject, icon: featherTrash2, danger: true, callback: () => void this.deleteProject()});
    }
    return actions;
  });

  readonly statusOptions = APARTMENT_STATUS_ORDER;
  readonly likedOptions = LIKED_OPTIONS;

  protected readonly featherArrowLeft = featherArrowLeft;
  protected readonly featherChevronRight = featherChevronRight;
  protected readonly featherCheckCircle = featherCheckCircle;
  protected readonly featherEdit = featherEdit;
  protected readonly featherMoreHorizontal = featherMoreHorizontal;
  protected readonly featherPlus = featherPlus;
  protected readonly featherRotateCcw = featherRotateCcw;
  protected readonly featherShare2 = featherShare2;
  protected readonly featherTrash2 = featherTrash2;

  constructor() {
    this.route.paramMap.subscribe(params => {
      const idStr = params.get('id');
      if (idStr) {
        const id = Number(idStr);
        this.projectId.set(id);
        void this.load(id);
      }
    });
  }

  private async load(id: number): Promise<void> {
    this.isLoading.set(true);
    this.loadError.set(false);
    try {
      const [projectRes, apartmentsRes] = await Promise.all([
        getHousingProjectView({path: {object_id: id}}),
        paginateApartmentsView({path: {project_id: id}, query: {page: 0, page_size: 200}}),
      ]);
      this.project.set(projectRes.data);
      this.apartments.set(apartmentsRes.data.data);
    } catch {
      this.loadError.set(true);
    } finally {
      this.isLoading.set(false);
    }
  }

  toggleExpand(apartment: ApartmentSchema): void {
    this.expandedIds.update(prev => {
      const next = new Set(prev);
      if (next.has(apartment.id)) {
        next.delete(apartment.id);
      } else {
        next.add(apartment.id);
      }
      return next;
    });
  }

  async onStatusChange(apartment: ApartmentSchema, value: string): Promise<void> {
    await this.patchApartment(apartment, {status: value as ApartmentStatus});
  }

  async onLikedChange(apartment: ApartmentSchema, value: string): Promise<void> {
    await this.patchApartment(apartment, {liked_level: value === '' ? null : Number(value)});
  }

  private async patchApartment(
    apartment: ApartmentSchema,
    body: {status?: ApartmentStatus; liked_level?: number | null},
  ): Promise<void> {
    this.savingFieldId.set(apartment.id);
    try {
      const res = await updateApartmentView({body, path: {object_id: apartment.id}});
      this.apartments.update(prev => prev.map(p => (p.id === apartment.id ? res.data : p)));
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().common.error, text: `${err}`});
    } finally {
      this.savingFieldId.set(null);
    }
  }

  async editProject(): Promise<void> {
    const id = this.projectId();
    if (id !== null) {
      await this.routingService.navigateToApartmentHuntEditProject(id);
    }
  }

  async toggleFinished(): Promise<void> {
    const id = this.projectId();
    if (id === null || this.isUpdatingStatus()) {
      return;
    }
    const finished = this.isFinished();
    const t = this.t();
    const confirmed = await this.dialogService.getBooleanFromConfirmationDialog({
      title: finished ? t.detail.reopenTitle : t.detail.finishTitle,
      text: finished ? t.detail.reopenText : t.detail.finishText,
      confirmActionName: finished ? t.detail.reopen : t.detail.finish,
      cancelActionName: t.common.cancel,
    });
    if (!confirmed) {
      return;
    }
    this.isUpdatingStatus.set(true);
    try {
      const res = finished
        ? await reopenHousingProjectView({body: {}, path: {object_id: id}})
        : await finishHousingProjectView({body: {}, path: {object_id: id}});
      this.project.set(res.data);
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: t.common.error, text: `${err}`});
    } finally {
      this.isUpdatingStatus.set(false);
    }
  }

  async openShareDialog(): Promise<void> {
    const id = this.projectId();
    if (id === null) {
      return;
    }
    const t = this.t().detail;
    await this.dialogService.open(ShareDialogComponent, {
      objectId: id,
      isOwner: this.isOwner(),
      title: t.shareTitle,
      subtitle: t.shareSubtitle,
      listMembers: async (objectId: number) => {
        const data = (await listProjectMembersView({path: {object_id: objectId}})).data;
        return {members: data.members, pendingInvitations: data.pending_invitations};
      },
      share: async (objectId: number, identifier: string) => {
        await shareHousingProjectView({body: {identifier, role: 'collaborator'}, path: {object_id: objectId}});
      },
      unshare: async (objectId: number, identifier: string) => {
        await unshareHousingProjectView({body: {identifier}, path: {object_id: objectId}});
      },
    }, 45);
    const res = await getHousingProjectView({path: {object_id: id}});
    this.project.set(res.data);
  }

  async deleteProject(): Promise<void> {
    const project = this.project();
    if (project === null) {
      return;
    }
    const t = this.t();
    const confirmed = await this.dialogService.getBooleanFromTextConfirmationDialog({
      title: t.detail.deleteProject,
      text: t.detail.deleteProjectText,
      label: t.detail.projectName,
      validationText: project.name,
      confirmActionName: t.detail.deleteProject,
      cancelActionName: t.common.cancel,
    });
    if (!confirmed) {
      return;
    }
    try {
      await deleteHousingProjectView({path: {object_id: project.id}});
      await this.routingService.navigateToApartmentHunt();
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: t.common.error, text: `${err}`});
    }
  }

  async addApartment(): Promise<void> {
    const id = this.projectId();
    if (id !== null) {
      await this.routingService.navigateToApartmentHuntNewApartment(id);
    }
  }

  async editApartment(apartment: ApartmentSchema): Promise<void> {
    const id = this.projectId();
    if (id !== null) {
      await this.routingService.navigateToApartmentHuntEditApartment(id, apartment.id);
    }
  }

  async deleteApartment(apartment: ApartmentSchema): Promise<void> {
    const t = this.t();
    const confirmed = await this.dialogService.getBooleanFromConfirmationDialog({
      title: t.detail.deleteApartment,
      text: fill(t.detail.deleteApartmentText, {name: apartment.title || apartment.full_address || t.detail.thisApartment}),
      confirmActionName: t.common.delete,
      danger: true,
      cancelActionName: t.common.cancel,
    });
    if (!confirmed) {
      return;
    }
    try {
      await deleteApartmentView({path: {object_id: apartment.id}});
      this.apartments.update(prev => prev.filter(p => p.id !== apartment.id));
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: t.common.error, text: `${err}`});
    }
  }
}
