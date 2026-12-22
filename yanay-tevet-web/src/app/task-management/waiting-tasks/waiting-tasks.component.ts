import {Component, computed, inject, signal} from '@angular/core';
import {takeUntilDestroyed} from '@angular/core/rxjs-interop';
import {RouterLink} from '@angular/router';
import {bootstrapRobot} from '@ng-icons/bootstrap-icons';
import {NgIcon} from '@ng-icons/core';
import {filter, fromEvent, merge} from 'rxjs';
import {listWaitingTasksView, TaskSchema, WaitingTaskSchema} from '../../../generated-files/api/task-management';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {LanguageService} from '../../shared/i18n/language.service';
import {injectStrings} from '../../shared/i18n/strings';
import {RoutingService} from '../../shared/services/routing.service';
import {AnswerDialogComponent, AnswerDialogData} from '../dialogs/answer-dialog/answer-dialog.component';
import {TASKS_STRINGS} from '../i18n';

/** Every task that waits for an answer, in all the user's projects. Shows nothing when there are none. */
@Component({
  selector: 'app-waiting-tasks',
  standalone: true,
  imports: [NgIcon, RouterLink],
  templateUrl: './waiting-tasks.component.html',
})
export class WaitingTasksComponent {
  private readonly dialogService = inject(DialogService);
  private readonly languageService = inject(LanguageService);
  private readonly routingService = inject(RoutingService);
  protected readonly t = injectStrings(TASKS_STRINGS);

  private readonly tasks = signal<WaitingTaskSchema[]>([]);

  readonly rows = computed(() => {
    const format = new Intl.DateTimeFormat(this.languageService.language(), {dateStyle: 'medium', timeStyle: 'short'});
    return this.tasks().map(task => ({
      task,
      projectUrl: this.routingService.getTaskProjectUrl(task.project_id),
      asker: task.question.session_name || task.question.author_name,
      when: format.format(new Date(task.question.created_at)),
    }));
  });

  protected readonly bootstrapRobot = bootstrapRobot;

  constructor() {
    void this.load();
    // Questions come from Claude sessions while this page is in the background.
    merge(
      fromEvent(document, 'visibilitychange').pipe(filter(() => document.visibilityState === 'visible')),
      fromEvent<PageTransitionEvent>(window, 'pageshow').pipe(filter(event => event.persisted)),
    ).pipe(takeUntilDestroyed()).subscribe(() => void this.load());
  }

  private async load(): Promise<void> {
    try {
      const {data} = await listWaitingTasksView({throwOnError: true});
      this.tasks.set(data.tasks);
    } catch {
      // The projects below still work, and showing the page again retries.
    }
  }

  async answer(task: WaitingTaskSchema): Promise<void> {
    const saved = await this.dialogService.open<AnswerDialogData, TaskSchema>(
      AnswerDialogComponent, {taskId: task.id, taskName: task.name, question: task.question});
    if (saved) {
      this.tasks.update(tasks => tasks.filter(other => other.id !== task.id));
    }
    // Also after a cancel: the question may have been answered elsewhere while the dialog was open.
    await this.load();
  }
}
