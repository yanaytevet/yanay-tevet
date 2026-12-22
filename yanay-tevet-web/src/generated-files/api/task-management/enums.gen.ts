export enum ProjectStatusEnum {
  ACTIVE = 'active',
  ARCHIVED = 'archived',
}

export enum ProjectRoleEnum {
  OWNER = 'owner',
  COLLABORATOR = 'collaborator',
}

export enum TaskLogKindEnum {
  NOTE = 'note',
  QUESTION = 'question',
  ANSWER = 'answer',
}

export enum TaskPriorityEnum {
  NONE = 'none',
  LOW = 'low',
  MEDIUM = 'medium',
  HIGH = 'high',
  URGENT = 'urgent',
}

export enum TaskStatusEnum {
  TODO = 'todo',
  IN_PROGRESS = 'in_progress',
  WAITING = 'waiting',
  DONE = 'done',
  CANCELLED = 'cancelled',
}
