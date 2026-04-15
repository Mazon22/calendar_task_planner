from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..models.task import Task, TaskPriority, TaskStatus


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def create_task(
        self,
        title: str,
        due_date: datetime,
        status: TaskStatus = TaskStatus.TODO,
        description: str = "",
        category: str = "Общая",
        priority: TaskPriority = TaskPriority.MEDIUM,
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            due_date=due_date,
            category=category,
            priority=priority,
            status=status,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_task(self, task_id: int) -> Task | None:
        return self.db.query(Task).filter(Task.id == task_id).first()

    def get_tasks(
        self,
        selected_date: date | None = None,
        scope: str = "day",
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
        category: str | None = None,
        search_query: str | None = None,
        only_overdue: bool = False,
        only_today: bool = False,
        sort_by: str = "due_date",
        descending: bool = False,
    ) -> list[Task]:
        query = self.db.query(Task)

        target_date = selected_date or date.today()
        if only_today:
            scope = "day"
            target_date = date.today()

        if scope == "day":
            query = self._apply_date_range(query, target_date, target_date)
        elif scope == "month":
            start_of_month = target_date.replace(day=1)
            end_of_month = self._end_of_month(target_date)
            query = self._apply_date_range(query, start_of_month, end_of_month)
        elif scope == "week":
            start_of_week = target_date - timedelta(days=target_date.weekday())
            end_of_week = start_of_week + timedelta(days=6)
            query = self._apply_date_range(query, start_of_week, end_of_week)
        elif scope == "today":
            today = date.today()
            query = self._apply_date_range(query, today, today)
        elif scope == "overdue":
            query = query.filter(Task.due_date < datetime.now(), Task.status != TaskStatus.DONE)
        elif scope == "all":
            pass
        else:
            query = self._apply_date_range(query, target_date, target_date)

        if only_overdue:
            query = query.filter(Task.due_date < datetime.now(), Task.status != TaskStatus.DONE)

        if status:
            query = query.filter(Task.status == status)

        if priority:
            query = query.filter(Task.priority == priority)

        if category:
            query = query.filter(Task.category == category)

        if search_query:
            query = query.filter(
                or_(
                    Task.title.contains(search_query),
                    Task.description.contains(search_query),
                    Task.category.contains(search_query),
                )
            )

        tasks = query.all()
        return self._sort_tasks(tasks, sort_by=sort_by, descending=descending)

    def get_overview_counts(self, selected_date: date | None = None) -> dict[str, int]:
        tasks = self.get_tasks(scope="all")
        today = date.today()
        now = datetime.now()

        return {
            "total": len(tasks),
            "completed": sum(1 for task in tasks if task.status == TaskStatus.DONE or task.is_completed),
            "overdue": sum(1 for task in tasks if task.due_date < now and task.status != TaskStatus.DONE),
            "today": sum(1 for task in tasks if task.due_date.date() == today),
        }

    def update_task(self, task_id: int, **kwargs: Any) -> Task | None:
        task = self.get_task(task_id)
        if task:
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)

            if "status" in kwargs:
                task.is_completed = kwargs["status"] == TaskStatus.DONE

            self.db.commit()
            self.db.refresh(task)
        return task

    def delete_task(self, task_id: int) -> bool:
        task = self.get_task(task_id)
        if task:
            self.db.delete(task)
            self.db.commit()
            return True
        return False

    def mark_as_done(self, task_id: int) -> Task | None:
        return self.update_task(task_id, status=TaskStatus.DONE)

    def _apply_date_range(self, query, start_date: date, end_date: date):
        return query.filter(
            Task.due_date >= datetime.combine(start_date, datetime.min.time()),
            Task.due_date <= datetime.combine(end_date, datetime.max.time()),
        )

    def _end_of_month(self, value: date) -> date:
        if value.month == 12:
            return value.replace(day=31)
        next_month = value.replace(day=28) + timedelta(days=4)
        return next_month.replace(day=1) - timedelta(days=1)

    def _sort_tasks(self, tasks: list[Task], sort_by: str, descending: bool) -> list[Task]:
        priority_order = {
            TaskPriority.URGENT: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.MEDIUM: 2,
            TaskPriority.LOW: 3,
        }
        status_order = {
            TaskStatus.TODO: 0,
            TaskStatus.IN_PROGRESS: 1,
            TaskStatus.REVIEW: 2,
            TaskStatus.DONE: 3,
        }
        now = datetime.now()
        today = date.today()

        def activity_rank(task: Task) -> int:
            if task.status == TaskStatus.DONE or task.is_completed:
                return 3
            if task.due_date < now:
                return 0
            if task.due_date.date() == today:
                return 1
            return 2

        def key(task: Task):
            if sort_by == "overdue_first":
                return (
                    activity_rank(task),
                    task.due_date,
                    priority_order.get(task.priority, 99),
                    task.title.lower(),
                )
            if sort_by == "priority":
                return (
                    activity_rank(task),
                    priority_order.get(task.priority, 99),
                    task.due_date,
                    task.title.lower(),
                )
            if sort_by == "status":
                return (
                    status_order.get(task.status, 99),
                    task.due_date,
                    task.title.lower(),
                )
            if sort_by == "title":
                return activity_rank(task), task.title.lower(), task.due_date
            if sort_by == "created_at":
                return activity_rank(task), task.created_at or datetime.min
            if sort_by == "created_at_desc":
                created_at = task.created_at or datetime.min
                reverse_stamp = -(
                    created_at.toordinal() * 86400
                    + created_at.hour * 3600
                    + created_at.minute * 60
                    + created_at.second
                )
                return activity_rank(task), reverse_stamp
            return activity_rank(task), task.due_date, task.title.lower()

        return sorted(tasks, key=key, reverse=descending)
