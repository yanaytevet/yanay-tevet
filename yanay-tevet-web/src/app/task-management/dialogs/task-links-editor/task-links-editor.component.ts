import {Component, computed, model} from '@angular/core';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherPlus, featherX} from '@ng-icons/feather-icons';
import {injectStrings} from '../../../shared/i18n/strings';
import {TASKS_STRINGS} from '../../i18n';
import {TaskLink} from '../../task-management.constants';

const MAX_LINKS = 50;

/** Edits a task's links as rows of a label and a target. Rows may be unfinished; the dialog checks them on save. */
@Component({
  selector: 'app-task-links-editor',
  standalone: true,
  imports: [NgIcon],
  providers: [provideIcons({featherPlus, featherX})],
  templateUrl: './task-links-editor.component.html',
})
export class TaskLinksEditorComponent {
  protected readonly t = injectStrings(TASKS_STRINGS);

  readonly links = model.required<TaskLink[]>();
  readonly isFull = computed(() => this.links().length >= MAX_LINKS);

  protected readonly featherPlus = featherPlus;
  protected readonly featherX = featherX;

  addRow(): void {
    this.links.update(links => [...links, {label: '', target: ''}]);
  }

  removeRow(index: number): void {
    this.links.update(links => links.filter((_, i) => i !== index));
  }

  setLabel(index: number, event: Event): void {
    this.change(index, {label: (event.target as HTMLInputElement).value});
  }

  setTarget(index: number, event: Event): void {
    this.change(index, {target: (event.target as HTMLInputElement).value});
  }

  private change(index: number, change: Partial<TaskLink>): void {
    this.links.update(links => links.map((link, i) => (i === index ? {...link, ...change} : link)));
  }
}
