import {Component, computed, inject, input, OnInit, signal} from '@angular/core';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {bootstrapRobot} from '@ng-icons/bootstrap-icons';
import {NgIcon} from '@ng-icons/core';
import {featherTrash2} from '@ng-icons/feather-icons';
import {
  addTaskLogEntryView,
  deleteTaskLogEntryView,
  listTaskLogView,
  TaskLogEntrySchema,
} from '../../../generated-files/api/task-management';
import {AuthenticationService} from '../../common/authentication/authentication.service';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {LanguageService} from '../../shared/i18n/language.service';
import {injectStrings} from '../../shared/i18n/strings';
import {TASKS_STRINGS} from '../i18n';

/** A task's work log. Notes are saved and deleted at once, apart from the dialog's own Save. */
@Component({
  selector: 'app-task-log',
  standalone: true,
  imports: [NgIcon, ReactiveFormsModule],
  templateUrl: './task-log.component.html',
})
export class TaskLogComponent implements OnInit {
  readonly taskId = input.required<number>();
  // The question a waiting task still needs answered, which can't be deleted.
  readonly openQuestionId = input<number | null>(null);

  private readonly authService = inject(AuthenticationService);
  private readonly dialogService = inject(DialogService);
  private readonly languageService = inject(LanguageService);
  protected readonly t = injectStrings(TASKS_STRINGS);

  private readonly entries = signal<TaskLogEntrySchema[]>([]);
  readonly isLoading = signal<boolean>(true);
  readonly isSaving = signal<boolean>(false);
  readonly error = signal<'load' | 'save' | null>(null);
  readonly noteCtrl = new FormControl<string>('', {nonNullable: true});

  readonly rows = computed(() => {
    const format = new Intl.DateTimeFormat(this.languageService.language(), {dateStyle: 'medium', timeStyle: 'short'});
    const userId = this.authService.user()?.id;
    return this.entries().map(entry => ({
      ...entry,
      writer: entry.session_name || entry.author_name,
      when: format.format(new Date(entry.created_at)),
      canDelete: entry.author_id === userId && entry.id !== this.openQuestionId(),
    }));
  });

  protected readonly bootstrapRobot = bootstrapRobot;
  protected readonly featherTrash2 = featherTrash2;

  ngOnInit(): void {
    void this.load();
  }

  private async load(): Promise<void> {
    try {
      const {data} = await listTaskLogView({path: {object_id: this.taskId()}, throwOnError: true});
      this.entries.set(data.entries);
    } catch {
      this.error.set('load');
    } finally {
      this.isLoading.set(false);
    }
  }

  /** False when a typed note could not be saved, or is still being saved. */
  async addNote(): Promise<boolean> {
    const text = this.noteCtrl.value.trim();
    if (!text) {
      return true;
    }
    if (this.isSaving()) {
      return false;
    }
    this.isSaving.set(true);
    this.error.set(null);
    try {
      const {data} = await addTaskLogEntryView({path: {object_id: this.taskId()}, body: {text}, throwOnError: true});
      this.entries.update(entries => [data, ...entries.filter(entry => entry.id !== data.id)]);
      this.noteCtrl.setValue('');
      return true;
    } catch {
      this.error.set('save');
      return false;
    } finally {
      this.isSaving.set(false);
    }
  }

  async deleteEntry(id: number): Promise<void> {
    const t = this.t();
    const confirmed = await this.dialogService.getBooleanFromConfirmationDialog({
      title: t.log.deleteEntry,
      text: t.log.deleteConfirm,
      confirmActionName: t.detail.delete,
      danger: true,
      cancelActionName: t.cancel,
    });
    if (!confirmed) {
      return;
    }
    this.error.set(null);
    try {
      await deleteTaskLogEntryView({path: {object_id: id}, throwOnError: true});
      this.entries.update(entries => entries.filter(entry => entry.id !== id));
    } catch {
      this.error.set('save');
    }
  }
}
