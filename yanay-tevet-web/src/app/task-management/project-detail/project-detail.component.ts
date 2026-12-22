import {NgTemplateOutlet} from '@angular/common';
import {CdkDragDrop, CdkDragStart, DragDropModule, moveItemInArray} from '@angular/cdk/drag-drop';
import {Component, computed, DestroyRef, inject, signal} from '@angular/core';
import {takeUntilDestroyed} from '@angular/core/rxjs-interop';
import {FormControl, ReactiveFormsModule} from '@angular/forms';
import {ActivatedRoute, RouterLink} from '@angular/router';
import {isAxiosError} from 'axios';
import {debounceTime, filter, fromEvent, merge, Subject, Subscription} from 'rxjs';
import {bootstrapGripVertical, bootstrapRobot} from '@ng-icons/bootstrap-icons';
import {NgIcon, provideIcons} from '@ng-icons/core';
import {
  featherArchive,
  featherArrowLeft,
  featherChevronDown,
  featherChevronRight,
  featherClock,
  featherCornerDownRight,
  featherEdit,
  featherExternalLink,
  featherHash,
  featherMoreHorizontal,
  featherPlus,
  featherRotateCcw,
  featherShare2,
  featherTrash2,
} from '@ng-icons/feather-icons';
import {
  archiveTaskProjectView,
  createTaskView,
  deleteTaskProjectView,
  deleteTaskView,
  getTaskProjectView,
  getTaskView,
  listTaskProjectMembersView,
  listTaskTagsView,
  paginateTasksView,
  releaseTaskView,
  reorderTasksView,
  shareTaskProjectView,
  TaskPriority,
  TaskProjectSchema,
  TaskSchema,
  unarchiveTaskProjectView,
  unshareTaskProjectView,
  updateTaskView,
} from '../../../generated-files/api/task-management';
import {MenuButtonComponent, MenuItem, SEPARATOR} from '../../common/components/menu-button/menu-button.component';
import {CelebrationService} from '../../common/components/celebration/celebration.service';
import {AuthenticationService} from '../../common/authentication/authentication.service';
import {UserWebsocketsService} from '../../common/services/user-websockets.service';
import {DialogService} from '../../common/dialogs/dialogs.service';
import {ShareDialogComponent} from '../../common/dialogs/share-dialog/share-dialog.component';
import {RoutingService} from '../../shared/services/routing.service';
import {PageHeaderComponent} from '../../common/components/page/page-header/page-header.component';
import {EmptyStateComponent} from '../../common/components/page/empty-state/empty-state.component';
import {LoadingStateComponent} from '../../common/components/page/loading-state/loading-state.component';
import {ErrorStateComponent} from '../../common/components/page/error-state/error-state.component';
import {
  TaskDialogComponent,
  TaskDialogData,
  TaskDialogResult,
  TaskDialogValues,
} from '../dialogs/task-dialog/task-dialog.component';
import {AnswerDialogComponent, AnswerDialogData} from '../dialogs/answer-dialog/answer-dialog.component';
import {
  linkHref,
  formatRepeatDays,
  formatResetTime,
  TASK_PRIORITY_CHIP_CLASS,
} from '../task-management.constants';
import {LanguageService} from '../../shared/i18n/language.service';
import {fill, injectStrings, plural} from '../../shared/i18n/strings';
import {TASKS_STRINGS} from '../i18n';
import {CheckboxMarkComponent} from '../../common/components/inputs/checkbox-mark/checkbox-mark.component';

@Component({
  selector: 'app-task-project-detail',
  standalone: true,
  imports: [CheckboxMarkComponent, 
    NgIcon, NgTemplateOutlet, ReactiveFormsModule, MenuButtonComponent, RouterLink, DragDropModule,
    PageHeaderComponent, EmptyStateComponent, LoadingStateComponent, ErrorStateComponent,
  ],
  providers: [provideIcons({
  featherArchive,
  featherArrowLeft,
  featherChevronDown,
  featherChevronRight,
  featherClock,
  featherCornerDownRight,
  featherEdit,
  featherExternalLink,
  featherHash,
  featherMoreHorizontal,
  featherPlus,
  featherRotateCcw,
  featherShare2,
  featherTrash2,
})],
  templateUrl: './project-detail.component.html',
})
export class ProjectDetailComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly routingService = inject(RoutingService);
  private readonly dialogService = inject(DialogService);
  private readonly authService = inject(AuthenticationService);
  private readonly celebrationService = inject(CelebrationService);
  private readonly languageService = inject(LanguageService);
  private readonly userWebsocketsService = inject(UserWebsocketsService);
  private readonly destroyRef = inject(DestroyRef);
  protected readonly t = injectStrings(TASKS_STRINGS);

  readonly allProjectsUrl = this.routingService.getTaskManagementUrl();

  readonly projectId = signal<number | null>(null);
  readonly project = signal<TaskProjectSchema | null>(null);
  readonly tasks = signal<TaskSchema[]>([]);
  readonly isLoading = signal<boolean>(true);
  readonly loadError = signal<boolean>(false);
  readonly isUpdatingStatus = signal<boolean>(false);
  readonly savingTaskId = signal<number | null>(null);
  readonly showDone = signal<boolean>(false);
  private readonly tagsEverywhere = signal<string[]>([]);
  private readonly selectedTag = signal<string | null>(null);

  readonly newTaskCtrl = new FormControl<string>('', {nonNullable: true});
  readonly isAdding = signal<boolean>(false);

  readonly addingSubtaskFor = signal<number | null>(null);
  readonly newSubtaskCtrl = new FormControl<string>('', {nonNullable: true});
  readonly isAddingSubtask = signal<boolean>(false);

  // A background refresh that overlaps a write is dropped, so it can't put back what the write changed,
  // and runs again once the writes are done.
  private pendingWrites = 0;
  private writeVersion = 0;
  private syncAfterWrites = false;
  private syncAfterLoad = false;
  // Only the newest refresh is shown, since an older answer can arrive after it.
  private syncRun = 0;
  // New tasks mid-drag would shift the list under the finger, so a refresh waits for the drop.
  private draggedRow: HTMLElement | null = null;
  private syncAfterDrag = false;
  // Several changes in a row, such as Claude adding a list of tasks, make one refresh.
  private readonly changedElsewhere = new Subject<void>();
  private liveSubscription: Subscription | null = null;

  readonly isOwner = computed(() => {
    const project = this.project();
    return !!project && project.owner_id === this.authService.user()?.id;
  });
  readonly isArchived = computed(() => this.project()?.status === 'archived');

  private readonly topLevel = computed(() => this.tasks().filter(t => t.parent_id === null));
  readonly closedById = computed(() =>
    Object.fromEntries(this.tasks().map(t => [t.id, t.status === 'done' || t.status === 'cancelled'])));

  readonly projectTags = computed(() =>
    [...new Set(this.tasks().flatMap(t => t.tags))]
      .sort((a, b) => a.localeCompare(b, this.languageService.language())));
  // A filter whose last task lost the tag switches itself off, as its button is gone too.
  readonly activeTag = computed(() => {
    const tag = this.selectedTag();
    return tag !== null && this.projectTags().includes(tag) ? tag : null;
  });
  private readonly knownTags = computed(() =>
    [...new Map([...this.tagsEverywhere(), ...this.projectTags()].map(tag => [tag.toLowerCase(), tag])).values()]);
  // A task shows, with all its subtasks, when it or one of them has the tag.
  private readonly shownTopLevel = computed(() => {
    const tag = this.activeTag();
    if (tag === null) {
      return this.topLevel();
    }
    const subtasks = this.subtasksByParent();
    return this.topLevel().filter(t =>
      t.tags.includes(tag) || (subtasks[t.id] ?? []).some(subtask => subtask.tags.includes(tag)));
  });
  readonly openTasks = computed(() => this.shownTopLevel().filter(t => !this.closedById()[t.id]));
  readonly closedTasks = computed(() => this.shownTopLevel().filter(t => this.closedById()[t.id]));

  readonly subtasksByParent = computed(() => {
    const map: Record<number, TaskSchema[]> = {};
    for (const task of this.tasks()) {
      if (task.parent_id !== null) {
        (map[task.parent_id] ??= []).push(task);
      }
    }
    return map;
  });

  readonly overdueById = computed(() => {
    const now = Date.now();
    return Object.fromEntries(this.tasks().map(t =>
      [t.id, !this.closedById()[t.id] && t.due_at !== null && new Date(t.due_at).getTime() < now]));
  });

  // The due-date chip text, with "overdue" added for open tasks past their due date.
  readonly dueLabelById = computed(() => {
    const language = this.languageService.language();
    const format = new Intl.DateTimeFormat(language, {month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'});
    const overdue = this.overdueById();
    const template = this.t().detail.dueOverdue;
    return Object.fromEntries(this.tasks()
      .filter(task => task.due_at !== null)
      .map(task => {
        const date = format.format(new Date(task.due_at as string));
        return [task.id, overdue[task.id] ? fill(template, {date}) : date];
      }));
  });

  readonly priorityChipById = computed(() =>
    Object.fromEntries(this.tasks().map(t => [t.id, TASK_PRIORITY_CHIP_CLASS[t.priority]])));
  readonly repeatLabelById = computed(() => {
    const language = this.languageService.language();
    const strings = this.t();
    return Object.fromEntries(this.tasks().map(t => [t.id, formatRepeatDays(t.repeat_days, strings, language)]));
  });
  readonly repeatTooltip = computed(() =>
    fill(this.t().repeat.tooltip, {time: formatResetTime(this.languageService.language())}));
  // Cancelled subtasks count as neither done nor left to do. Without any others there is nothing to show.
  readonly subtaskProgressById = computed(() => {
    const template = this.t().detail.subtasksDone;
    return Object.fromEntries(this.tasks()
      .map(t => ({id: t.id, done: t.done_subtask_count, total: t.subtask_count - t.cancelled_subtask_count}))
      .filter(({total}) => total > 0)
      .map(({id, done, total}) => [id, {text: `${done}/${total}`, aria: fill(template, {done, total})}]));
  });
  readonly linksById = computed(() =>
    Object.fromEntries(this.tasks().map(t => [t.id, t.links.map(link => {
      const href = linkHref(link.target);
      const text = href ? link.label || new URL(href).hostname : [link.label, link.target].filter(Boolean).join(' · ');
      return {href, text, target: link.target};
    })])));
  readonly claimLabelById = computed(() => {
    const template = this.t().claim.chipLabel;
    return Object.fromEntries(this.tasks()
      .filter(task => task.claimed_by)
      .map(task => [task.id, fill(template, {name: task.claimed_by})]));
  });
  readonly completedLabel = computed(() => {
    const t = this.t().detail;
    const closed = this.closedTasks();
    return fill(closed.some(task => task.status === 'cancelled') ? t.completedAndCancelled : t.completed,
      {count: closed.length.toLocaleString(this.languageService.language())});
  });

  readonly progress = computed(() => {
    const top = this.topLevel().filter(t => t.status !== 'cancelled');
    const total = top.length;
    const done = top.filter(t => t.status === 'done').length;
    return {total, done, pct: total === 0 ? 0 : Math.round((done / total) * 100)};
  });

  readonly headerSubtitle = computed(() => {
    const {total, done, pct} = this.progress();
    const t = this.t().detail;
    if (total === 0) {
      return this.topLevel().length === 0 ? t.noTasksYet : '';
    }
    return fill(t.progress, {done, total, pct});
  });

  // Share and Edit sit in the header; the rarer and riskier actions live behind "more".
  readonly overflowActions = computed<MenuItem[]>(() => {
    const t = this.t().detail;
    const actions: MenuItem[] = [
      {
        display: this.isArchived() ? t.unarchive : t.archive,
        icon: this.isArchived() ? featherRotateCcw : featherArchive,
        disabled: this.isUpdatingStatus(),
        callback: () => void this.toggleArchive(),
      },
    ];
    if (this.isOwner()) {
      actions.push(SEPARATOR);
      actions.push({display: t.deleteProject, icon: featherTrash2, danger: true, callback: () => void this.deleteProject()});
    }
    return actions;
  });

  readonly taskMenuActionsById = computed<Record<number, MenuItem[]>>(() =>
    Object.fromEntries(this.tasks().map(task => {
      const t = this.t().detail;
      const actions: MenuItem[] = [];
      if (task.parent_id === null) {
        actions.push({display: t.addSubtask, icon: featherPlus, callback: () => this.toggleAddSubtask(task)});
      }
      actions.push({display: t.edit, icon: featherEdit, callback: () => void this.editTask(task)});
      actions.push({display: t.delete, icon: featherTrash2, danger: true, callback: () => void this.deleteTask(task)});
      return [task.id, actions];
    })));


  protected readonly featherArchive = featherArchive;
  protected readonly featherArrowLeft = featherArrowLeft;
  protected readonly featherChevronDown = featherChevronDown;
  protected readonly featherChevronRight = featherChevronRight;
  protected readonly featherClock = featherClock;
  protected readonly featherCornerDownRight = featherCornerDownRight;
  protected readonly featherEdit = featherEdit;
  protected readonly featherExternalLink = featherExternalLink;
  protected readonly featherHash = featherHash;
  protected readonly featherMoreHorizontal = featherMoreHorizontal;
  protected readonly featherPlus = featherPlus;
  protected readonly featherRotateCcw = featherRotateCcw;
  protected readonly featherShare2 = featherShare2;
  protected readonly featherTrash2 = featherTrash2;
  protected readonly bootstrapGripVertical = bootstrapGripVertical;
  protected readonly bootstrapRobot = bootstrapRobot;

  constructor() {
    this.route.paramMap.subscribe(params => {
      const idStr = params.get('id');
      if (idStr) {
        const id = Number(idStr);
        this.projectId.set(id);
        this.selectedTag.set(null);
        void this.load(id);
        void this.subscribeToChanges(id);
      }
    });

    // A tab left open overnight still shows yesterday's ticks, and other people and Claude change tasks too.
    // iPhone Safari restores a page from its back-forward cache without always firing visibilitychange.
    merge(
      fromEvent(document, 'visibilitychange').pipe(filter(() => document.visibilityState === 'visible')),
      fromEvent<PageTransitionEvent>(window, 'pageshow').pipe(filter(event => event.persisted)),
    ).pipe(takeUntilDestroyed()).subscribe(() => void this.sync());

    // A hidden page skips it: showing the page again refreshes it anyway.
    this.changedElsewhere.pipe(
      debounceTime(300),
      filter(() => document.visibilityState === 'visible'),
      takeUntilDestroyed(),
    ).subscribe(() => void this.sync());
    // Sent on every (re)connection, so changes made while the connection was down are picked up too.
    this.userWebsocketsService.websocketConnectedToGroupListener$.pipe(
      filter(event => event.group_name === `task_project_${this.projectId()}`),
      takeUntilDestroyed(),
    ).subscribe(() => this.changedElsewhere.next());
    this.destroyRef.onDestroy(() => this.liveSubscription?.unsubscribe());
  }

  private async subscribeToChanges(id: number): Promise<void> {
    this.liveSubscription?.unsubscribe();
    this.liveSubscription = null;
    await this.userWebsocketsService.finishedConnecting();
    if (this.destroyRef.destroyed || id !== this.projectId()) {
      return;
    }
    const subscription = await this.userWebsocketsService.websocketGroupSubscribe(
      'task_project', {project_id: id}, () => this.changedElsewhere.next());
    // The page may have closed or moved to another project while the server answered.
    if (this.destroyRef.destroyed || id !== this.projectId()) {
      subscription.unsubscribe();
      return;
    }
    this.liveSubscription = subscription;
  }

  onDragStarted(event: CdkDragStart): void {
    this.draggedRow = event.source.element.nativeElement;
  }

  // A row removed while it is dragged never reports the drag's end, but it is no longer in the page.
  private isDragging(): boolean {
    return this.draggedRow?.isConnected ?? false;
  }

  onDragEnded(): void {
    this.draggedRow = null;
    if (this.syncAfterDrag) {
      this.syncAfterDrag = false;
      this.changedElsewhere.next();
    }
  }

  private async load(id: number): Promise<void> {
    this.isLoading.set(true);
    this.loadError.set(false);
    try {
      const {project, tasks} = await this.fetch(id);
      this.project.set(project);
      this.tasks.set(tasks);
    } catch {
      this.loadError.set(true);
    } finally {
      this.isLoading.set(false);
    }
    if (this.syncAfterLoad) {
      this.syncAfterLoad = false;
      void this.sync();
    }
    void this.loadTags();
  }

  private async fetch(id: number): Promise<{project: TaskProjectSchema; tasks: TaskSchema[]}> {
    const [projectRes, tasksRes] = await Promise.all([
      getTaskProjectView({path: {object_id: id}}),
      paginateTasksView({path: {project_id: id}, query: {page: 0, page_size: 500}}),
    ]);
    return {project: projectRes.data, tasks: tasksRes.data.data};
  }

  private async sync(): Promise<void> {
    const id = this.projectId();
    if (this.isLoading()) {
      this.syncAfterLoad = true;
      return;
    }
    if (id === null || this.loadError()) {
      return;
    }
    if (this.pendingWrites > 0) {
      this.syncAfterWrites = true;
      return;
    }
    if (this.isDragging()) {
      this.syncAfterDrag = true;
      return;
    }
    const version = this.writeVersion;
    const run = ++this.syncRun;
    try {
      const {project, tasks} = await this.fetch(id);
      if (id !== this.projectId() || run !== this.syncRun) {
        return;
      }
      if (this.isDragging()) {
        this.syncAfterDrag = true;
        return;
      }
      if (version !== this.writeVersion) {
        void this.sync();
        return;
      }
      this.project.set(project);
      this.tasks.set(tasks);
    } catch {
      // A failed background refresh is not actionable; the next time the page is shown retries.
    }
  }

  private async runWrite<T>(write: () => Promise<T>): Promise<T> {
    this.pendingWrites += 1;
    this.writeVersion += 1;
    try {
      return await write();
    } finally {
      this.pendingWrites -= 1;
      if (this.pendingWrites === 0 && this.syncAfterWrites) {
        this.syncAfterWrites = false;
        void this.sync();
      }
    }
  }

  private async loadTags(): Promise<void> {
    try {
      const {data} = await listTaskTagsView({throwOnError: true});
      this.tagsEverywhere.set(data.tags);
    } catch {
      // Only suggestions while typing; this project's own tags are still offered.
    }
  }

  toggleTagFilter(tag: string): void {
    this.selectedTag.set(this.activeTag() === tag ? null : tag);
  }

  async addTask(): Promise<void> {
    const name = this.newTaskCtrl.value.trim();
    const tag = this.activeTag();
    const projectId = this.projectId();
    if (!name || projectId === null || this.isAdding()) {
      return;
    }
    this.isAdding.set(true);
    try {
      const res = await this.runWrite(() => createTaskView({
        // Tagged like the tasks on show, or it would vanish behind the filter.
        body: {project_id: projectId, name, tags: tag === null ? [] : [tag]},
      }));
      this.tasks.update(prev => [...prev, res.data]);
      this.newTaskCtrl.setValue('');
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    } finally {
      this.isAdding.set(false);
    }
  }

  toggleAddSubtask(parent: TaskSchema): void {
    this.newSubtaskCtrl.setValue('');
    this.addingSubtaskFor.update(curr => (curr === parent.id ? null : parent.id));
  }

  async addSubtask(parent: TaskSchema): Promise<void> {
    const name = this.newSubtaskCtrl.value.trim();
    const projectId = this.projectId();
    if (!name || projectId === null || this.isAddingSubtask()) {
      return;
    }
    this.isAddingSubtask.set(true);
    try {
      const res = await this.runWrite(() => createTaskView({body: {project_id: projectId, name, parent_id: parent.id}}));
      this.tasks.update(prev => [...prev, res.data]);
      this.newSubtaskCtrl.setValue('');
      this.addingSubtaskFor.set(null);
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    } finally {
      this.isAddingSubtask.set(false);
    }
  }

  async toggleDone(task: TaskSchema): Promise<void> {
    if (this.savingTaskId() !== null) {
      return;
    }
    if (task.status === 'cancelled') {
      await this.patchTask(task, {status: 'todo'});
      return;
    }
    const becomingDone = task.status !== 'done';
    if (becomingDone) {
      this.celebrationService.celebrate();
    }
    await this.patchTask(task, {status: becomingDone ? 'done' : 'todo'});
  }

  async editTask(task: TaskSchema): Promise<void> {
    let base = task;
    let refused: TaskDialogData['refused'];
    while (true) {
      const edits = await this.openTaskDialog(base, refused);
      if (!edits || Object.keys(edits).length === 0) {
        return;
      }
      const saved = await this.saveEdits(base, edits);
      if (!saved) {
        return;
      }
      ({base, refused} = saved);
    }
  }

  private openTaskDialog(task: TaskSchema, refused: TaskDialogData['refused']): Promise<TaskDialogResult | null> {
    return this.dialogService.open<TaskDialogData, TaskDialogResult>(
      TaskDialogComponent,
      {
        title: this.t().detail.editTask,
        confirmActionName: this.t().save,
        ...this.dialogValues(task),
        showStatus: true,
        taskId: task.id,
        openQuestionId: task.question?.id ?? null,
        knownTags: this.knownTags(),
        refused,
      },
      50,
    );
  }

  private dialogValues(task: TaskSchema): TaskDialogValues {
    return {
      name: task.name,
      description: task.description,
      status: task.status,
      priority: task.priority,
      dueAt: task.due_at,
      isRepeating: task.is_repeating,
      repeatDays: task.repeat_days,
      links: task.links.map(link => ({label: link.label ?? '', target: link.target})),
      tags: task.tags,
    };
  }

  // Null once there is nothing left to do. When the same field was changed elsewhere since the task was read,
  // the save is refused, and this gives the newer task and the edits to show again.
  private async saveEdits(
    task: TaskSchema, edits: TaskDialogResult,
  ): Promise<{base: TaskSchema; refused: NonNullable<TaskDialogData['refused']>} | null> {
    // Fields the user didn't change are undefined here, and are left out of the request.
    const body = {
      name: edits.name,
      description: edits.description,
      status: edits.status,
      priority: edits.priority,
      due_at: edits.dueAt,
      is_repeating: edits.isRepeating,
      repeat_days: edits.repeatDays,
      links: edits.links,
      tags: edits.tags,
      question: edits.question,
    };
    let base = task;
    while (true) {
      if (await this.patchTask(base, {...body, seen_updated_at: base.updated_at}) !== 'refused') {
        return null;
      }
      const newer = await this.refetchTask(task.id);
      if (!newer) {
        return null;
      }
      const before = this.dialogValues(task);
      const now = this.dialogValues(newer);
      const clashes = (Object.keys(edits) as (keyof TaskDialogValues)[])
        .filter(key => JSON.stringify(before[key]) !== JSON.stringify(now[key]));
      if (clashes.length > 0) {
        return {base: newer, refused: {edits, clashes}};
      }
      // Changed elsewhere and back again: nothing to show, so save over the version just read.
      base = newer;
    }
  }

  private async refetchTask(id: number): Promise<TaskSchema | null> {
    try {
      const {data} = await getTaskView({path: {object_id: id}, throwOnError: true});
      this.tasks.update(prev => prev.map(t => (t.id === id ? data : t)));
      return data;
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
      return null;
    }
  }

  async answer(task: TaskSchema): Promise<void> {
    if (!task.question) {
      return;
    }
    const saved = await this.runWrite(() => this.dialogService.open<AnswerDialogData, TaskSchema>(
      AnswerDialogComponent, {taskId: task.id, taskName: task.name, question: task.question!}));
    if (saved) {
      this.tasks.update(prev => prev.map(t => (t.id === saved.id ? saved : t)));
    }
  }

  async releaseClaim(task: TaskSchema): Promise<void> {
    const t = this.t();
    const format = new Intl.DateTimeFormat(this.languageService.language(), {dateStyle: 'medium', timeStyle: 'short'});
    const confirmed = await this.dialogService.getBooleanFromConfirmationDialog({
      title: t.claim.releaseTitle,
      text: fill(t.claim.releaseText, {name: task.claimed_by, date: format.format(new Date(task.claimed_at!))}),
      confirmActionName: t.claim.release,
      cancelActionName: t.cancel,
    });
    if (!confirmed) {
      return;
    }
    try {
      const {data} = await this.runWrite(() =>
        releaseTaskView({body: {claimed_by: task.claimed_by}, path: {object_id: task.id}, throwOnError: true}));
      this.tasks.update(prev => prev.map(other => (other.id === data.id ? data : other)));
    } catch (err) {
      if (isAxiosError(err) && err.response?.status === 409) {
        // Another session holds it by now: show that one instead of ending its claim.
        await this.refetchTask(task.id);
        return;
      }
      await this.dialogService.showNotificationDialog({title: t.error, text: `${err}`});
    }
  }

  async setPriority(task: TaskSchema, priority: TaskPriority): Promise<void> {
    await this.patchTask(task, {priority});
  }

  private async patchTask(
    task: TaskSchema, body: Parameters<typeof updateTaskView>[0]['body'],
  ): Promise<'saved' | 'refused' | 'failed'> {
    this.savingTaskId.set(task.id);
    try {
      const res = await this.runWrite(() => updateTaskView({body, path: {object_id: task.id}, throwOnError: true}));
      this.tasks.update(prev => prev.map(t => (t.id === task.id ? res.data : t)));
      return 'saved';
    } catch (err) {
      if (isAxiosError(err) && err.response?.status === 409) {
        return 'refused';
      }
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
      return 'failed';
    } finally {
      this.savingTaskId.set(null);
    }
  }

  async deleteTask(task: TaskSchema): Promise<void> {
    const t = this.t();
    const subtaskCount = task.subtask_count;
    const text = subtaskCount > 0
      ? fill(plural(this.languageService.language(), subtaskCount, t.detail.deleteTaskWithSubtasks), {name: task.name})
      : fill(t.detail.deleteTaskConfirm, {name: task.name});
    const confirmed = await this.dialogService.getBooleanFromConfirmationDialog({
      title: t.detail.deleteTask,
      text,
      confirmActionName: t.detail.delete,
      danger: true,
      cancelActionName: t.cancel,
    });
    if (!confirmed) {
      return;
    }
    try {
      await this.runWrite(() => deleteTaskView({path: {object_id: task.id}}));
      this.tasks.update(prev => prev.filter(t => t.id !== task.id && t.parent_id !== task.id));
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    }
  }

  async toggleArchive(): Promise<void> {
    const id = this.projectId();
    if (id === null || this.isUpdatingStatus()) {
      return;
    }
    this.isUpdatingStatus.set(true);
    try {
      if (this.isArchived()) {
        await this.runWrite(() => unarchiveTaskProjectView({body: {}, path: {object_id: id}}));
      } else {
        await this.runWrite(() => archiveTaskProjectView({body: {}, path: {object_id: id}}));
      }
      const res = await getTaskProjectView({path: {object_id: id}});
      this.project.set(res.data);
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    } finally {
      this.isUpdatingStatus.set(false);
    }
  }

  async openShareDialog(): Promise<void> {
    const id = this.projectId();
    if (id === null) {
      return;
    }
    await this.dialogService.open(ShareDialogComponent, {
      objectId: id,
      isOwner: this.isOwner(),
      title: this.t().detail.shareTitle,
      subtitle: this.t().detail.shareSubtitle,
      listMembers: async (objectId: number) => {
        const data = (await listTaskProjectMembersView({path: {object_id: objectId}})).data;
        return {members: data.members, pendingInvitations: data.pending_invitations};
      },
      share: async (objectId: number, identifier: string) => {
        await shareTaskProjectView({body: {identifier, role: 'collaborator'}, path: {object_id: objectId}});
      },
      unshare: async (objectId: number, identifier: string) => {
        await unshareTaskProjectView({body: {identifier}, path: {object_id: objectId}});
      },
    }, 45);
    const res = await getTaskProjectView({path: {object_id: id}});
    this.project.set(res.data);
  }

  async editProject(): Promise<void> {
    const id = this.projectId();
    if (id !== null) {
      await this.routingService.navigateToTaskProjectEdit(id);
    }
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
      cancelActionName: t.cancel,
    });
    if (!confirmed) {
      return;
    }
    try {
      await deleteTaskProjectView({path: {object_id: project.id}});
      await this.routingService.navigateToTaskManagement();
    } catch (err) {
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    }
  }

  toggleShowDone(): void {
    this.showDone.update(v => !v);
  }

  onDropTopLevel(event: CdkDragDrop<TaskSchema[]>): void {
    if (event.previousIndex === event.currentIndex) {
      return;
    }
    const ids = this.openTasks().map(t => t.id);
    moveItemInArray(ids, event.previousIndex, event.currentIndex);
    void this.reorder(null, ids);
  }

  onDropSubtask(parentId: number, event: CdkDragDrop<TaskSchema[]>): void {
    if (event.previousIndex === event.currentIndex) {
      return;
    }
    const ids = (this.subtasksByParent()[parentId] ?? []).map(t => t.id);
    moveItemInArray(ids, event.previousIndex, event.currentIndex);
    void this.reorder(parentId, ids);
  }

  private async reorder(parentId: number | null, orderedIds: number[]): Promise<void> {
    const projectId = this.projectId();
    if (projectId === null) {
      return;
    }
    const previous = this.tasks();
    this.tasks.set(this.applyOrder(previous, parentId, orderedIds));
    try {
      await this.runWrite(() => reorderTasksView({path: {project_id: projectId}, body: {parent_id: parentId, ordered_ids: orderedIds}}));
    } catch (err) {
      this.tasks.set(previous);
      await this.dialogService.showNotificationDialog({title: this.t().error, text: `${err}`});
    }
  }

  private applyOrder(tasks: TaskSchema[], parentId: number | null, orderedIds: number[]): TaskSchema[] {
    const pos = new Map(orderedIds.map((id, i) => [id, i]));
    const reordered = tasks
      .filter(t => t.parent_id === parentId && pos.has(t.id))
      .sort((a, b) => (pos.get(a.id) ?? 0) - (pos.get(b.id) ?? 0));
    let i = 0;
    return tasks.map(t => (t.parent_id === parentId && pos.has(t.id) ? reordered[i++] : t));
  }
}
