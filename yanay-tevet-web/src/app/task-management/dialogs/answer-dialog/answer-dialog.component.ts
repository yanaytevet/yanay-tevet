import {Component, signal} from '@angular/core';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {isAxiosError} from 'axios';
import {answerTaskView, TaskSchema} from '../../../../generated-files/api/task-management';
import {BaseDialogComponent} from '../../../common/dialogs/base-dialog.component';
import {injectStrings} from '../../../shared/i18n/strings';
import {TASKS_STRINGS} from '../../i18n';

export interface AnswerDialogData {
  taskId: number;
  taskName: string;
  question: {id: number; text: string};
}

/** Answers a waiting task's question, and gives the task as it is after that. */
@Component({
  selector: 'app-answer-dialog',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './answer-dialog.component.html',
})
export class AnswerDialogComponent extends BaseDialogComponent<AnswerDialogData, TaskSchema> {
  protected readonly t = injectStrings(TASKS_STRINGS);
  readonly answerCtrl = new FormControl<string>('', {nonNullable: true});
  readonly isSending = signal<boolean>(false);
  readonly error = signal<'closed' | 'failed' | null>(null);

  async send(): Promise<void> {
    const text = this.answerCtrl.value.trim();
    if (!text || this.isSending()) {
      return;
    }
    this.isSending.set(true);
    this.error.set(null);
    try {
      const {data} = await answerTaskView({
        path: {object_id: this.data.taskId}, body: {question_id: this.data.question.id, text}, throwOnError: true,
      });
      this.emitClose(data);
    } catch (err) {
      this.error.set(isAxiosError(err) && err.response?.status === 409 ? 'closed' : 'failed');
    } finally {
      this.isSending.set(false);
    }
  }
}
