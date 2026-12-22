import {Component, computed, inject, signal} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherRotateCcw, featherX} from '@ng-icons/feather-icons';
import {TaskPriority, TaskStatus} from '../../../../generated-files/api/task-management';
import {BaseDialogComponent} from '../../../common/dialogs/base-dialog.component';
import {
  describeRepeatSchedule,
  formatRepeatDays,
  REPEAT_PRESETS,
  TASK_PRIORITY_ORDER,
  WEEKDAY_VALUES,
  weekdayNames,
} from '../../task-management.constants';
import {LanguageService} from '../../../shared/i18n/language.service';
import {fill, injectStrings} from '../../../shared/i18n/strings';
import {TASKS_STRINGS} from '../../i18n';
import {CheckboxMarkComponent} from '../../../common/components/inputs/checkbox-mark/checkbox-mark.component';

export interface TaskDialogItineraryList {
  id: number;
  name: string;
}

export interface TaskDialogData {
  title: string;
  confirmActionName: string;
  name: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  dueAt: string | null;
  isRepeating: boolean;
  repeatDays: number[];
  itineraryListId: number | null;
  showStatus: boolean;
  itineraryLists: TaskDialogItineraryList[];
}

interface TaskDialogValues {
  name: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  dueAt: string | null;
  isRepeating: boolean;
  repeatDays: number[];
  itineraryListId: number | null;
}

/** Only the fields the user changed, so a save can't put back old values of the others. */
export type TaskDialogResult = Partial<TaskDialogValues>;

@Component({
  selector: 'app-task-dialog',
  standalone: true,
  imports: [CheckboxMarkComponent, ReactiveFormsModule, NgIcon],
  providers: [provideIcons({featherRotateCcw, featherX})],
  templateUrl: './task-dialog.component.html',
})
export class TaskDialogComponent extends BaseDialogComponent<TaskDialogData, TaskDialogResult> {
  private readonly languageService = inject(LanguageService);
  protected readonly t = injectStrings(TASKS_STRINGS);

  readonly nameCtrl = new FormControl<string>('', {nonNullable: true});
  readonly descriptionCtrl = new FormControl<string>('', {nonNullable: true});
  readonly priorityCtrl = new FormControl<TaskPriority>('none', {nonNullable: true});
  readonly dueAtCtrl = new FormControl<string>('', {nonNullable: true});
  readonly itineraryListCtrl = new FormControl<number | null>(null);

  readonly isDone = signal<boolean>(false);
  // The dialog only switches done on and off: a task that wasn't done keeps the status it came with.
  private readonly openStatus: TaskStatus = this.data.status === 'done' ? 'todo' : this.data.status;
  readonly status = computed<TaskStatus>(() => this.isDone() ? 'done' : this.openStatus);
  readonly isRepeating = signal<boolean>(false);
  readonly repeatDays = signal<number[]>([]);

  readonly priorityOrder = TASK_PRIORITY_ORDER;
  readonly weekdays = WEEKDAY_VALUES;
  readonly repeatPresets = REPEAT_PRESETS;

  readonly weekdayNames = computed(() => weekdayNames(this.languageService.language()));
  readonly daySelected = computed(() => {
    const selected = new Set(this.repeatDays());
    return Object.fromEntries(WEEKDAY_VALUES.map(d => [d, selected.has(d)]));
  });
  readonly repeatSummary = computed(() =>
    fill(this.t().dialog.repeats, {
      days: formatRepeatDays(this.repeatDays(), this.t(), this.languageService.language()),
    }));
  readonly repeatScheduleText = computed(() =>
    describeRepeatSchedule(this.repeatDays(), this.t(), this.languageService.language()));

  private readonly nameValue = toSignal(this.nameCtrl.valueChanges, {initialValue: ''});
  readonly canSave = computed(() => !!this.nameValue()?.trim());

  private readonly initialValues: TaskDialogValues;

  protected readonly featherRotateCcw = featherRotateCcw;
  protected readonly featherX = featherX;

  constructor() {
    super();
    this.nameCtrl.setValue(this.data.name);
    this.descriptionCtrl.setValue(this.data.description);
    this.isDone.set(this.data.status === 'done');
    this.isRepeating.set(this.data.isRepeating);
    this.repeatDays.set([...this.data.repeatDays]);
    this.priorityCtrl.setValue(this.data.priority);
    this.itineraryListCtrl.setValue(this.data.itineraryListId);
    if (this.data.dueAt) {
      this.dueAtCtrl.setValue(this.toDatetimeLocal(this.data.dueAt));
    }
    // Read back from the controls, which drop seconds and outer spaces, so that alone isn't a change.
    this.initialValues = this.readValues();
  }

  toggleDone(): void {
    this.isDone.update(v => !v);
  }

  toggleRepeating(): void {
    this.isRepeating.update(v => !v);
  }

  toggleDay(value: number): void {
    this.repeatDays.update(days =>
      days.includes(value)
        ? days.filter(d => d !== value)
        : [...days, value].sort((a, b) => a - b));
  }

  applyPreset(days: number[]): void {
    this.repeatDays.set([...days]);
  }

  onSave(): void {
    const values = this.readValues();
    if (!values.name) {
      return;
    }
    const changes: TaskDialogResult = Object.fromEntries(
      Object.entries(values).filter(([key, value]) =>
        JSON.stringify(value) !== JSON.stringify(this.initialValues[key as keyof TaskDialogValues])));
    // One setting in two fields: the server drops repeat days sent for a task that no longer repeats.
    if (changes.isRepeating !== undefined || changes.repeatDays !== undefined) {
      changes.isRepeating = values.isRepeating;
      changes.repeatDays = values.repeatDays;
    }
    this.emitClose(changes);
  }

  private readValues(): TaskDialogValues {
    const local = this.dueAtCtrl.value.trim();
    return {
      name: this.nameCtrl.value.trim(),
      description: this.descriptionCtrl.value.trim(),
      status: this.status(),
      priority: this.priorityCtrl.value,
      dueAt: local ? new Date(local).toISOString() : null,
      isRepeating: this.isRepeating(),
      repeatDays: this.isRepeating() ? this.repeatDays() : [],
      itineraryListId: this.itineraryListCtrl.value ?? null,
    };
  }

  onClose(): void {
    this.emitClose(null);
  }

  private toDatetimeLocal(iso: string): string {
    const date = new Date(iso);
    const offsetMs = date.getTimezoneOffset() * 60000;
    return new Date(date.getTime() - offsetMs).toISOString().slice(0, 16);
  }
}
