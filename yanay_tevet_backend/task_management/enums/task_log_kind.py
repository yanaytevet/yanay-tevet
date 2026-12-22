from common.base_enum import BaseEnum


class TaskLogKind(BaseEnum):
    NOTE = 'note'
    # What a waiting task needs answered. The newest one is the current question.
    QUESTION = 'question'
    ANSWER = 'answer'
