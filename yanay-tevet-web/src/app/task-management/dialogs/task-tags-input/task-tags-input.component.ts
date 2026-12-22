import {Component, computed, input, model} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {featherX} from '@ng-icons/feather-icons';
import {fill, injectStrings} from '../../../shared/i18n/strings';
import {TASKS_STRINGS} from '../../i18n';

const MAX_TAGS = 20;
const MAX_SUGGESTIONS = 8;

/** A task's tags, with the ones already in use offered below the field. Enter or a comma adds one. */
@Component({
  selector: 'app-task-tags-input',
  standalone: true,
  imports: [ReactiveFormsModule, NgIcon],
  providers: [provideIcons({featherX})],
  templateUrl: './task-tags-input.component.html',
})
export class TaskTagsInputComponent {
  protected readonly t = injectStrings(TASKS_STRINGS);

  readonly tags = model.required<string[]>();
  readonly knownTags = input<string[]>([]);

  readonly draftCtrl = new FormControl<string>('', {nonNullable: true});
  private readonly draft = toSignal(this.draftCtrl.valueChanges, {initialValue: ''});

  readonly isFull = computed(() => this.tags().length >= MAX_TAGS);
  readonly suggestions = computed(() => {
    const used = new Set(this.tags().map(tag => tag.toLowerCase()));
    const typed = this.draft().trim().toLowerCase();
    return this.knownTags()
      .filter(tag => !used.has(tag.toLowerCase()) && tag.toLowerCase().includes(typed))
      .slice(0, MAX_SUGGESTIONS);
  });
  readonly removeLabels = computed(() =>
    Object.fromEntries(this.tags().map(tag => [tag, fill(this.t().dialog.removeTag, {tag})])));

  protected readonly featherX = featherX;

  onEnter(event: Event): void {
    // Enter also confirms a word in Japanese or Chinese input, which isn't the end of the tag.
    if ((event as KeyboardEvent).isComposing) {
      return;
    }
    event.preventDefault();
    this.addDraft();
  }

  onInput(): void {
    if (/[,،，、]/.test(this.draftCtrl.value)) {
      this.addDraft();
    }
  }

  /** Also called by the dialog on save, so a tag typed without Enter isn't lost. Adding it when the field loses
   * focus would move the Save button from under the pointer in the middle of the click. */
  addDraft(): void {
    this.add(this.draftCtrl.value.split(/[,،，、]/));
    this.draftCtrl.setValue('');
  }

  addSuggestion(tag: string): void {
    this.add([tag]);
    this.draftCtrl.setValue('');
  }

  remove(tag: string): void {
    this.tags.update(tags => tags.filter(t => t !== tag));
  }

  private add(added: string[]): void {
    const tags = [...this.tags()];
    const known = new Map(this.knownTags().map(tag => [tag.toLowerCase(), tag]));
    for (const text of added) {
      const tag = text.trim().replace(/\s+/g, ' ');
      const key = tag.toLowerCase();
      if (tag && tags.length < MAX_TAGS && !tags.some(t => t.toLowerCase() === key)) {
        tags.push(known.get(key) ?? tag);
      }
    }
    this.tags.set(tags);
  }
}
