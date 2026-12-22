import {Component, computed, inject, signal} from '@angular/core';
import {RouterLink} from '@angular/router';
import {NgIcon} from '@ng-icons/core';
import {featherBarChart2, featherGlobe, featherPlus} from '@ng-icons/feather-icons';
import {
  createWorkoutPlanView,
  paginateWorkoutPlansView,
  paginateWorkoutsView,
  WorkoutPlanSchema,
  WorkoutSchema,
} from '../../../generated-files/api/workout-plan';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {EmptyStateComponent} from '../../common/components/page/empty-state/empty-state.component';
import {LoadingStateComponent} from '../../common/components/page/loading-state/loading-state.component';
import {PageHeaderComponent} from '../../common/components/page/page-header/page-header.component';
import {plural} from '../../shared/i18n/strings';
import {RoutingService} from '../../shared/services/routing.service';
import {WorkoutI18nService} from '../shared/workout-i18n.service';

@Component({
  selector: 'app-workout-plans-list',
  imports: [NgIcon, RouterLink, PageHeaderComponent, EmptyStateComponent, LoadingStateComponent],
  templateUrl: './plans-list.component.html',
})
export class PlansListComponent {
  private readonly routingService = inject(RoutingService);
  private readonly dialogService = inject(DialogService);
  protected readonly i18n = inject(WorkoutI18nService);

  readonly plans = signal<WorkoutPlanSchema[]>([]);
  readonly workouts = signal<WorkoutSchema[]>([]);
  readonly isLoading = signal<boolean>(true);

  readonly progressUrl = this.routingService.getWorkoutProgressUrl();
  readonly planUrls = computed(() =>
    Object.fromEntries(this.plans().map(plan => [plan.id, this.routingService.getWorkoutPlanDetailUrl(plan.id)])),
  );
  readonly planDaySummaries = computed(() =>
    Object.fromEntries(this.plans().map(plan => [plan.id, plan.day_names.filter(name => name).join(' · ')])),
  );
  readonly planDayCounts = computed(() => {
    const t = this.i18n.t();
    const language = this.i18n.language();
    return Object.fromEntries(this.plans().map(plan => [plan.id, plural(language, plan.day_names.length, t.dayCount)]));
  });
  readonly workoutSetCounts = computed(() => {
    const t = this.i18n.t();
    const language = this.i18n.language();
    return Object.fromEntries(this.workouts().map(workout => [workout.id, plural(language, workout.set_count, t.setCount)]));
  });
  readonly workoutUrls = computed(() =>
    Object.fromEntries(this.workouts().map(workout => [workout.id, this.routingService.getWorkoutUrl(workout.id)])),
  );
  readonly workoutDates = computed(() => {
    const format = new Intl.DateTimeFormat(this.i18n.language(), {weekday: 'short', day: 'numeric', month: 'short'});
    return Object.fromEntries(this.workouts().map(workout => [workout.id, format.format(new Date(workout.started_at))]));
  });

  protected readonly featherPlus = featherPlus;
  protected readonly featherBarChart2 = featherBarChart2;
  protected readonly featherGlobe = featherGlobe;

  constructor() {
    void this.load();
  }

  private async load(): Promise<void> {
    this.isLoading.set(true);
    try {
      const [plans, workouts] = await Promise.all([
        paginateWorkoutPlansView({query: {page: 0, page_size: 100}}),
        paginateWorkoutsView({query: {page: 0, page_size: 5}}),
      ]);
      this.plans.set(plans.data.data);
      this.workouts.set(workouts.data.data);
    } finally {
      this.isLoading.set(false);
    }
  }

  async createPlan(): Promise<void> {
    const t = this.i18n.t();
    const name = await this.dialogService.getTextFromInputDialog({
      title: t.newPlan, text: '', label: t.planName, confirmActionName: t.createPlan, cancelActionName: t.cancel,
    });
    if (!name?.trim()) {
      return;
    }
    try {
      const res = await createWorkoutPlanView({body: {name: name.trim()}});
      await this.routingService.navigateToWorkoutPlanDetail(res.data.id);
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.i18n.t().error, text: `${err}`});
    }
  }

  async chooseLanguage(): Promise<void> {
    await this.i18n.chooseLanguage();
  }
}
