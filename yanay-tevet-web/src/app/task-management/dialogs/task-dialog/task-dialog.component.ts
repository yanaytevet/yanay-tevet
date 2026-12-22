import {Component, computed, inject, signal, viewChild} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherRotateCcw, featherX} from '@ng-icons/feather-icons';
import {TaskPriority, TaskStatus} from '../../../../generated-files/api/task-management';
import {BaseDialogComponent} from '../../../common/dialogs/base-dialog.component';
import {
  describeRepeatSchedule,
  formatRepeatDays,
  normalizeLinkTarget,
  REPEAT_PRESETS,
  TASK_PRIORITY_ORDER,
  TASK_STATUS_ORDER,
  TaskLink,
  WEEKDAY_VALUES,
  weekdayNames,
} from '../../task-management.constants';
import {LanguageService} from '../../../shared/i18n/language.service';
import {fill, injectStrings} from '../../../shared/i18n/strings';
import {TASKS_STRINGS} from '../../i18n';
import {CheckboxMarkComponent} from '../../../common/components/inputs/checkbox-mark/checkbox-mark.component';
import {TaskLinksEditorComponent} from '../task-links-editor/task-links-editor.component';
import {TaskLogComponent} from '../../task-log/task-log.component';
import {TaskTagsInputComponent} from '../task-tags-input/task-tags-input.component';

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
  links: TaskLink[];
  tags: string[];
  showStatus: boolean;
  /** The task whose work log to show. */
  taskId: number;
  openQuestionId: number | null;
  /** The tags already in use, offered while typing. */
  knownTags: string[];
  /** Set when a save was refused: the refused edits, shown again over the newer task in the other fields. */
  refused?: {edits: TaskDialogResult; clashes: (keyof TaskDialogValues)[]};
}

export interface TaskDialogValues {
  name: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  dueAt: string | null;
  isRepeating: boolean;
  repeatDays: number[];
  links: TaskLink[];
  tags: string[];
}

/** Only the fields the user changed, so a save can't put back old values of the others. */
export type TaskDialogResult = Partial<TaskDialogValues> & {
  /** Comes with a change to waiting: what the task waits on. */
  question?: string;
};

@Component({
  selector: 'app-task-dialog',
  standalone: true,
  imports: [CheckboxMarkComponent, ReactiveFormsModule, NgIcon, TaskLinksEditorComponent, TaskLogComponent, TaskTagsInputComponent],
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

  readonly statusCtrl = new FormControl<TaskStatus>('todo', {nonNullable: true});
  readonly questionCtrl = new FormControl<string>('', {nonNullable: true});
  readonly questionMissing = signal<boolean>(false);
  private readonly statusValue = toSignal(this.statusCtrl.valueChanges, {initialValue: this.data.status});
  // A task that already waits has its question in the work log.
  readonly needsQuestion = computed(() => this.statusValue() === 'waiting' && this.data.status !== 'waiting');
  readonly links = signal<TaskLink[]>([]);
  readonly tags = signal<string[]>([]);
  private readonly tagsInput = viewChild.required(TaskTagsInputComponent);
  private readonly taskLog = viewChild.required(TaskLogComponent);
  readonly linkNeedsTarget = signal<boolean>(false);
  readonly isRepeating = signal<boolean>(false);
  readonly repeatDays = signal<number[]>([]);

  readonly priorityOrder = TASK_PRIORITY_ORDER;
  readonly statusOrder = TASK_STATUS_ORDER;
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
  // The newer values of the fields that were changed both here and elsewhere.
  readonly newerValues = computed(() => {
    const clashes = new Set(this.data.refused?.clashes);
    const t = this.t();
    const language = this.languageService.language();
    const rows: {label: string; value: string}[] = [];
    if (clashes.has('name')) {
      rows.push({label: t.dialog.name, value: this.data.name});
    }
    if (clashes.has('description')) {
      rows.push({label: t.dialog.description, value: this.data.description || t.dialog.none});
    }
    if (clashes.has('status')) {
      rows.push({label: t.dialog.status, value: t.statuses[this.data.status]});
    }
    if (clashes.has('priority')) {
      rows.push({label: t.dialog.priority, value: t.priorities[this.data.priority]});
    }
    if (clashes.has('dueAt')) {
      const format = new Intl.DateTimeFormat(language, {dateStyle: 'medium', timeStyle: 'short'});
      rows.push({
        label: t.dialog.dueDate,
        value: this.data.dueAt ? format.format(new Date(this.data.dueAt)) : t.dialog.none,
      });
    }
    if (clashes.has('isRepeating') || clashes.has('repeatDays')) {
      rows.push({
        label: t.dialog.repeat,
        value: this.data.isRepeating
          ? fill(t.dialog.repeats, {days: formatRepeatDays(this.data.repeatDays, t, language)})
          : t.dialog.doesNotRepeat,
      });
    }
    if (clashes.has('tags')) {
      rows.push({label: t.dialog.tags, value: this.data.tags.join(', ') || t.dialog.none});
    }
    if (clashes.has('links')) {
      const lines = this.data.links.map(link => `${link.label} ${link.target}`.trim());
      rows.push({label: t.dialog.links, value: lines.join('\n') || t.dialog.none});
    }
    return rows;
  });
  readonly canSave = computed(() => !!this.nameValue()?.trim());

  private readonly initialValues: TaskDialogValues;

  protected readonly featherRotateCcw = featherRotateCcw;
  protected readonly featherX = featherX;

  constructor() {
    super();
    this.show(this.data);
    // Read back from the controls, which drop seconds and outer spaces, so that alone isn't a change.
    this.initialValues = this.readValues();
    if (this.data.refused) {
      this.show({...this.data, ...this.data.refused.edits});
      this.questionCtrl.setValue(this.data.refused.edits.question ?? '');
    }
  }

  private show(values: TaskDialogValues): void {
    this.nameCtrl.setValue(values.name);
    this.descriptionCtrl.setValue(values.description);
    this.statusCtrl.setValue(values.status);
    this.links.set(values.links.map(link => ({...link})));
    this.tags.set([...values.tags]);
    this.isRepeating.set(values.isRepeating);
    this.repeatDays.set([...values.repeatDays]);
    this.priorityCtrl.setValue(values.priority);
    this.dueAtCtrl.setValue(values.dueAt ? this.toDatetimeLocal(values.dueAt) : '');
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

  async onSave(): Promise<void> {
    this.tagsInput().addDraft();
    const values = this.readValues();
    if (!values.name) {
      return;
    }
    if (values.links.some(link => !link.target)) {
      this.linkNeedsTarget.set(true);
      return;
    }
    const changes: TaskDialogResult = Object.fromEntries(
      Object.entries(values).filter(([key, value]) =>
        JSON.stringify(value) !== JSON.stringify(this.initialValues[key as keyof TaskDialogValues])));
    if (this.needsQuestion()) {
      changes.question = this.questionCtrl.value.trim();
      if (!changes.question) {
        this.questionMissing.set(true);
        return;
      }
    }
    // One setting in two fields: the server drops repeat days sent for a task that no longer repeats.
    if (changes.isRepeating !== undefined || changes.repeatDays !== undefined) {
      changes.isRepeating = values.isRepeating;
      changes.repeatDays = values.repeatDays;
    }
    // A note typed but not added yet would be lost with the dialog.
    if (await this.taskLog().addNote()) {
      this.emitClose(changes);
    }
  }

  private readValues(): TaskDialogValues {
    const local = this.dueAtCtrl.value.trim();
    return {
      name: this.nameCtrl.value.trim(),
      description: this.descriptionCtrl.value.trim(),
      status: this.statusCtrl.value,
      priority: this.priorityCtrl.value,
      dueAt: local ? new Date(local).toISOString() : null,
      isRepeating: this.isRepeating(),
      repeatDays: this.isRepeating() ? this.repeatDays() : [],
      links: this.links()
        .map(link => ({label: link.label.trim(), target: normalizeLinkTarget(link.target)}))
        .filter(link => link.label || link.target),
      tags: this.tags(),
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
