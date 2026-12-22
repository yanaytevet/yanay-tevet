from collections import Counter

from django.db.models import QuerySet

from task_management.models.task import Task
from users.models import User


class TaskTagManager:
    """Tags have no table of their own: the ones that exist are those on the tasks the user can see."""

    def __init__(self, user: User) -> None:
        self.user = user

    async def count_tags(self) -> list[tuple[str, int]]:
        """Each tag once, with how many tasks carry it, most used first."""
        spellings = await self._count_spellings(self._visible_tasks())
        totals: Counter[str] = Counter()
        for tag, count in spellings.items():
            totals[tag.casefold()] += count
        preferred = self._preferred_spellings(spellings)
        return sorted(((preferred[key], count) for key, count in totals.items()), key=lambda row: (-row[1], row[0]))

    async def unify(self, tags: list[str], project_id: int, task_id: int | None = None) -> list[str]:
        """The tags without repeats, each spelled the way it already is: in this project first, so one project
        never holds two spellings, then in the user's other ones. The task itself doesn't count, so a tag
        that only it carries can be respelled."""
        if not tags:
            return []
        others = self._visible_tasks().exclude(id=task_id)
        known = {
            **self._preferred_spellings(await self._count_spellings(others)),
            **self._preferred_spellings(await self._count_spellings(
                Task.objects.filter(project_id=project_id).exclude(id=task_id))),
        }
        unified: dict[str, str] = {}
        for tag in tags:
            clean = ' '.join(tag.split())
            key = clean.casefold()
            unified.setdefault(key, known.get(key, clean))
        return list(unified.values())

    def _visible_tasks(self) -> QuerySet[Task]:
        return Task.objects.filter(project__memberships__user_id=self.user.id)

    async def _count_spellings(self, tasks: QuerySet[Task]) -> Counter[str]:
        # order_by() drops the model's default ordering, which nothing here needs.
        rows = tasks.exclude(tags=[]).order_by().values_list('tags', flat=True)
        return Counter([tag async for tags in rows for tag in tags])

    def _preferred_spellings(self, spellings: Counter[str]) -> dict[str, str]:
        preferred: dict[str, str] = {}
        for tag, _ in sorted(spellings.items(), key=lambda row: (-row[1], row[0])):
            preferred.setdefault(tag.casefold(), tag)
        return preferred
